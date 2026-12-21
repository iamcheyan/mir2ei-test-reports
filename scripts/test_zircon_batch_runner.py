import argparse
import importlib.util
import json
import pathlib
import subprocess
import tempfile
import threading
import urllib.error
import urllib.request
import unittest
from unittest import mock
import http.server

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("zircon_batch_runner", ROOT / "scripts/zircon_batch_runner.py")
zbr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zbr)


class BrokerStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = zbr.db_open(pathlib.Path(self.tmp.name) / "state.sqlite3")
        self.addCleanup(self.db.close)
        self.db.execute(
            "INSERT INTO jobs(id,kind,project,source_sha,status,updated_at,lease_seconds,max_attempts) VALUES(?,?,?,?,?,?,?,?)",
            (
                "singleplayer-dev-checks",
                "test",
                "Tests/SinglePlayerDevChecks/SinglePlayerDevChecks.csproj",
                "aee415ae3379",
                "pending",
                zbr.now(),
                900,
                2,
            ),
        )

    def test_expired_lease_waits_for_late_callback_then_recovers(self):
        import datetime as dt

        job = zbr.claim(self.db, "bot")
        old = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=3600)).isoformat()
        self.db.execute("UPDATE jobs SET started_at=? WHERE id=?", (old, job["id"]))
        zbr.expire(self.db, grace_seconds=60)
        row = self.db.execute("SELECT status,attempt_id,claim_after FROM jobs").fetchone()
        self.assertEqual(row["status"], "pending")
        self.assertEqual(row["attempt_id"], job["attempt_id"])
        self.assertIsNotNone(row["claim_after"])
        self.assertIsNone(zbr.claim(self.db, "bot", grace_seconds=60))
        result = {"id": job["id"], "attempt_id": job["attempt_id"], "exit_code": 0, "pi_exit_code": 0, "summary": "passed"}
        self.assertTrue(zbr.finish(self.db, result))
        self.assertEqual(self.db.execute("SELECT status FROM jobs").fetchone()[0], "done")
        self.assertTrue(zbr.finish(self.db, result))

    def test_expired_attempt_cannot_overwrite_new_attempt(self):
        import datetime as dt

        old_job = zbr.claim(self.db, "bot")
        old = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=3600)).isoformat()
        self.db.execute("UPDATE jobs SET started_at=? WHERE id=?", (old, old_job["id"]))
        zbr.expire(self.db, grace_seconds=0)
        new_job = zbr.claim(self.db, "bot", grace_seconds=0)
        self.assertNotEqual(old_job["attempt_id"], new_job["attempt_id"])
        with self.assertRaises(zbr.StaleAttempt):
            zbr.finish(
                self.db,
                {"id": old_job["id"], "attempt_id": old_job["attempt_id"], "exit_code": 0, "pi_exit_code": 0, "summary": "late"},
            )

    def test_http_rejects_missing_and_wrong_bearer(self):
        zbr.H.dbpath = pathlib.Path(self.tmp.name) / "http.sqlite"
        zbr.H.token = "s" * 48
        zbr.H.peer = None
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), zbr.H)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/v1/claim"
        for value in ("", "Bearer wrong"):
            request = urllib.request.Request(url, headers={"Authorization": value})
            with self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.urlopen(request)
            self.assertEqual(error.exception.code, 401)

    def test_claim_and_idempotent_result(self):
        job = zbr.claim(self.db, "bot_1")
        result = {"id": job["id"], "attempt_id": job["attempt_id"], "exit_code": 0, "pi_exit_code": 0, "summary": "passed"}
        self.assertTrue(zbr.finish(self.db, result))
        self.assertTrue(zbr.finish(self.db, result))
        self.assertEqual(self.db.execute("SELECT status FROM jobs").fetchone()[0], "done")

    def test_stale_attempt_rejected(self):
        job = zbr.claim(self.db, "bot_1")
        payload = {"id": job["id"], "attempt_id": "0" * 32, "exit_code": 0, "pi_exit_code": 0, "summary": "passed"}
        with self.assertRaises(zbr.StaleAttempt):
            zbr.finish(self.db, payload)

    def test_failed_attempt_requeued_then_terminal(self):
        job = zbr.claim(self.db, "bot")
        data = {"id": job["id"], "attempt_id": job["attempt_id"], "exit_code": 1, "pi_exit_code": 0, "summary": "test failure"}
        zbr.finish(self.db, data)
        self.assertEqual(self.db.execute("SELECT status FROM jobs").fetchone()[0], "pending")
        second = zbr.claim(self.db, "bot")
        self.assertNotEqual(job["attempt_id"], second["attempt_id"])
        data["attempt_id"] = second["attempt_id"]
        zbr.finish(self.db, data)
        self.assertEqual(self.db.execute("SELECT status FROM jobs").fetchone()[0], "failed")

    def test_explicit_retry_clears_old_attempt(self):
        job = zbr.claim(self.db, "bot")
        failure = {"id": job["id"], "attempt_id": job["attempt_id"], "exit_code": 1, "pi_exit_code": 0, "summary": "fail"}
        zbr.finish(self.db, failure)
        second = zbr.claim(self.db, "bot")
        failure["attempt_id"] = second["attempt_id"]
        zbr.finish(self.db, failure)
        self.assertEqual(zbr.retry_failed(self.db, job["id"]), 3)
        row = self.db.execute("SELECT status,attempt_id FROM jobs WHERE id=?", (job["id"],)).fetchone()
        self.assertEqual(row["status"], "pending")
        self.assertIsNone(row["attempt_id"])

    def test_command_builder_uses_allowlisted_shapes(self):
        command = zbr.command_for({"id": "singleplayer-dev-checks", "kind": "test", "project": zbr.BATCHES["singleplayer-dev-checks"][1]})
        self.assertEqual(command[1:3], ["run", "--project"])
        command = zbr.command_for({"id": "client-build", "kind": "build", "project": zbr.BATCHES["client-build"][1]})
        self.assertEqual(command[1:4], ["build", "Client/Client.csproj", "-c"])
        self.assertIn("-p:EnableWindowsTargeting=true", command)

    def test_private_token_and_outbox_modes_are_enforced(self):
        token = pathlib.Path(self.tmp.name) / "token"
        token.write_text("x" * 48)
        token.chmod(0o644)
        with self.assertRaises(ValueError):
            zbr.read_token(token)
        token.chmod(0o600)
        self.assertEqual(zbr.read_token(token), "x" * 48)
        outbox = pathlib.Path(self.tmp.name) / "outbox"
        payload = {"id": "singleplayer-dev-checks", "attempt_id": "a" * 32, "exit_code": 0, "pi_exit_code": 0, "summary": "ok"}
        path = zbr.persist_outbox(outbox, payload)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(outbox.stat().st_mode & 0o777, 0o700)

    def test_worker_once_returns_75_and_keeps_outbox_when_push_fails(self):
        outbox = pathlib.Path(self.tmp.name) / "outbox"
        token = pathlib.Path(self.tmp.name) / "token"
        token.write_text("t" * 48)
        token.chmod(0o600)
        job = {"id": "singleplayer-dev-checks", "attempt_id": "c" * 32, "source_sha": "aee415ae3379", "kind": "test", "project": zbr.BATCHES["singleplayer-dev-checks"][1]}
        args = argparse.Namespace(url="http://broker", token_file=token, outbox_dir=outbox, worker="grok-bot", poll=1, pi_timeout=5, source_sha="aee415ae3379", worktree=pathlib.Path(self.tmp.name), once=True)
        with mock.patch.object(zbr, "_claim", return_value=job), mock.patch.object(zbr, "run_pi", return_value={"exit_code": 0, "pi_exit_code": 0, "summary": "ok"}), mock.patch.object(zbr, "post_result", return_value="retry"):
            self.assertEqual(zbr.worker(args), 75)
        self.assertTrue(list(outbox.glob("*.json")))

    def test_outbox_survives_push_failure_and_is_removed_after_retry(self):
        outbox = pathlib.Path(self.tmp.name) / "outbox"
        payload = {"id": "singleplayer-dev-checks", "attempt_id": "b" * 32, "exit_code": 0, "pi_exit_code": 0, "summary": "ok"}
        path = zbr.persist_outbox(outbox, payload)
        with mock.patch.object(zbr, "post_result", return_value="retry"):
            self.assertFalse(zbr.drain_outbox(outbox, "http://broker", "t" * 48))
        self.assertTrue(path.exists())
        with mock.patch.object(zbr, "post_result", return_value="accepted"):
            self.assertTrue(zbr.drain_outbox(outbox, "http://broker", "t" * 48))
        self.assertFalse(path.exists())

    def test_manifest_is_allowlisted_and_ten_batches(self):
        rows = zbr.load_manifest()
        self.assertEqual(len(rows), 10)
        for row in rows:
            self.assertEqual((row[1], row[2]), zbr.BATCHES[row[0]])

    def test_enqueue_is_idempotent_and_refuses_mixed_source_sha(self):
        self.assertEqual(zbr.enqueue(self.db), 9)
        self.assertEqual(zbr.enqueue(self.db), 0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM jobs").fetchone()[0], 10)
        self.db.execute("UPDATE jobs SET source_sha='deadbeef1234' WHERE id='singleplayer-dev-checks'")
        with self.assertRaises(ValueError):
            zbr.enqueue(self.db)

    def test_manifest_rejects_command_override(self):
        path = pathlib.Path(self.tmp.name) / "bad.json"
        data = json.loads(zbr.MANIFEST_PATH.read_text())
        data["batches"][0]["project"] = "../../etc/passwd"
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            zbr.load_manifest(path)

    def test_worker_timeout_posts_result_and_requeues_with_finite_budget(self):
        db_path = pathlib.Path(self.tmp.name) / "timeout.sqlite3"
        db = zbr.db_open(db_path)
        db.execute(
            "INSERT INTO jobs(id,kind,project,source_sha,status,updated_at,lease_seconds,max_attempts) VALUES(?,?,?,?,?,?,?,?)",
            ("singleplayer-dev-checks", "test", "Tests/SinglePlayerDevChecks/SinglePlayerDevChecks.csproj", "aee415ae3379", "pending", zbr.now(), 900, 2),
        )
        db.close()
        token = pathlib.Path(self.tmp.name) / "timeout-token"
        token.write_text("u" * 48)
        token.chmod(0o600)
        outbox = pathlib.Path(self.tmp.name) / "timeout-outbox"
        zbr.H.dbpath = db_path
        zbr.H.token = "u" * 48
        zbr.H.peer = None
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), zbr.H)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        args = argparse.Namespace(url=f"http://127.0.0.1:{server.server_port}", token_file=token, outbox_dir=outbox, worker="grok-bot", poll=1, pi_timeout=1, source_sha="aee415ae3379", worktree=pathlib.Path(self.tmp.name), once=True)
        with mock.patch.object(zbr, "run_pi", side_effect=subprocess.TimeoutExpired("pi", 1)):
            self.assertEqual(zbr.worker(args), 0)
        db = zbr.db_open(db_path)
        row = db.execute("SELECT status,attempts,exit_code,pi_exit_code FROM jobs").fetchone()
        self.assertEqual((row["status"], row["attempts"], row["exit_code"], row["pi_exit_code"]), ("pending", 1, 124, 124))
        db.close()

    def test_worker_broker_end_to_end_with_machine_evidence(self):
        repo = pathlib.Path(self.tmp.name) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "test-user"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
        (repo / "README").write_text("test")
        subprocess.run(["git", "-C", str(repo), "add", "README"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)
        sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        db_path = pathlib.Path(self.tmp.name) / "e2e.sqlite3"
        db = zbr.db_open(db_path)
        db.execute(
            "INSERT INTO jobs(id,kind,project,source_sha,status,updated_at,lease_seconds,max_attempts) VALUES(?,?,?,?,?,?,?,?)",
            ("singleplayer-dev-checks", "test", "Tests/SinglePlayerDevChecks/SinglePlayerDevChecks.csproj", sha, "pending", zbr.now(), 900, 2),
        )
        db.close()
        token = pathlib.Path(self.tmp.name) / "token"
        token.write_text("t" * 48)
        token.chmod(0o600)
        fake_pi = pathlib.Path(self.tmp.name) / "pi"
        fake_pi.write_text(
            "#!/usr/bin/env python3\n"
            "import re, subprocess, sys\n"
            "prompt=sys.argv[-1]\n"
            "script=re.search(r'run exactly once: (.*?)\\. Do not', prompt).group(1)\n"
            "raise SystemExit(subprocess.call(['bash', script]))\n"
        )
        fake_pi.chmod(0o700)
        old_pi = zbr.PI
        old_command_for = zbr.command_for
        zbr.PI = fake_pi
        zbr.command_for = lambda job: ["/bin/true"]
        self.addCleanup(setattr, zbr, "PI", old_pi)
        self.addCleanup(setattr, zbr, "command_for", old_command_for)
        zbr.H.dbpath = db_path
        zbr.H.token = "t" * 48
        zbr.H.peer = None
        zbr.H.callback_grace = 0
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), zbr.H)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        args = argparse.Namespace(
            url=f"http://127.0.0.1:{server.server_port}",
            token_file=token,
            outbox_dir=pathlib.Path(self.tmp.name) / "outbox",
            worker="grok-bot",
            poll=1,
            pi_timeout=10,
            source_sha=sha,
            worktree=repo,
            once=True,
        )
        self.assertEqual(zbr.worker(args), 0)
        db = zbr.db_open(db_path)
        self.assertEqual(db.execute("SELECT status FROM jobs").fetchone()[0], "done")
        db.close()
        self.assertFalse(list((pathlib.Path(self.tmp.name) / "outbox").glob("*.json")))

    def test_pi_success_requires_machine_readable_evidence(self):
        repo = pathlib.Path(self.tmp.name) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "test-user"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
        (repo / "README").write_text("test")
        subprocess.run(["git", "-C", str(repo), "add", "README"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)
        sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        fake_pi = pathlib.Path(self.tmp.name) / "pi"
        fake_pi.write_text("#!/bin/sh\nexit 0\n")
        fake_pi.chmod(0o700)
        old_pi = zbr.PI
        zbr.PI = fake_pi
        self.addCleanup(setattr, zbr, "PI", old_pi)
        job = {"id": "singleplayer-dev-checks", "kind": "test", "project": zbr.BATCHES["singleplayer-dev-checks"][1], "source_sha": sha}
        with self.assertRaisesRegex(ValueError, "machine-readable"):
            zbr.run_pi(job, 5, repo)


if __name__ == "__main__":
    unittest.main()
