import importlib.util, pathlib, tempfile, threading, urllib.error, urllib.request, unittest, http.server

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('zircon_batch_runner',ROOT/'scripts/zircon_batch_runner.py')
zbr=importlib.util.module_from_spec(spec); spec.loader.exec_module(zbr)

class BrokerStateTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
  self.db=zbr.db_open(pathlib.Path(self.tmp.name)/'state.sqlite3'); self.addCleanup(self.db.close)
  self.db.execute("INSERT INTO jobs(id,kind,project,source_sha,status,updated_at,lease_seconds,max_attempts) VALUES(?,?,?,?,?,?,?,?)",('singleplayer-dev-checks','test','Tests/SinglePlayerDevChecks/SinglePlayerDevChecks.csproj','aee415ae3379','pending',zbr.now(),900,2))
 def test_expired_lease_retries_then_stalls(self):
  import datetime as dt
  job=zbr.claim(self.db,'bot')
  old=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(seconds=3600)).isoformat()
  self.db.execute("UPDATE jobs SET started_at=? WHERE id=?",(old,job['id']))
  zbr.expire(self.db); self.assertEqual(self.db.execute('SELECT status FROM jobs').fetchone()[0],'pending')
  job=zbr.claim(self.db,'bot'); self.db.execute("UPDATE jobs SET started_at=? WHERE id=?",(old,job['id']))
  zbr.expire(self.db); self.assertEqual(self.db.execute('SELECT status FROM jobs').fetchone()[0],'stalled')
 def test_http_rejects_missing_and_wrong_bearer(self):
  zbr.H.dbpath=pathlib.Path(self.tmp.name)/'http.sqlite'; zbr.H.token='s'*48; zbr.H.peer=None
  server=http.server.ThreadingHTTPServer(('127.0.0.1',0),zbr.H); thread=threading.Thread(target=server.serve_forever); thread.start(); self.addCleanup(server.server_close); self.addCleanup(thread.join); self.addCleanup(server.shutdown)
  url=f'http://127.0.0.1:{server.server_port}/v1/claim'
  for value in ('','Bearer wrong'):
   req=urllib.request.Request(url,headers={'Authorization':value})
   with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(req)
   self.assertEqual(e.exception.code,401)
 def test_claim_and_idempotent_result(self):
  job=zbr.claim(self.db,'bot_1'); self.assertEqual(job['id'],'singleplayer-dev-checks')
  result={'id':job['id'],'attempt_id':job['attempt_id'],'exit_code':0,'pi_exit_code':0,'summary':'passed'}
  self.assertTrue(zbr.finish(self.db,result)); self.assertTrue(zbr.finish(self.db,result))
  self.assertEqual(self.db.execute('SELECT status FROM jobs').fetchone()[0],'done')
 def test_stale_attempt_rejected(self):
  job=zbr.claim(self.db,'bot_1'); payload={'id':job['id'],'attempt_id':'0'*32,'exit_code':0,'pi_exit_code':0,'summary':'passed'}
  with self.assertRaises(ValueError): zbr.finish(self.db,payload)
 def test_failed_attempt_requeued_then_terminal(self):
  j=zbr.claim(self.db,'bot'); d={'id':j['id'],'attempt_id':j['attempt_id'],'exit_code':1,'pi_exit_code':0,'summary':'test failure'}
  zbr.finish(self.db,d); self.assertEqual(self.db.execute('SELECT status FROM jobs').fetchone()[0],'pending')
  j2=zbr.claim(self.db,'bot'); self.assertNotEqual(j['attempt_id'],j2['attempt_id'])
  d['attempt_id']=j2['attempt_id']; zbr.finish(self.db,d)
  self.assertEqual(self.db.execute('SELECT status FROM jobs').fetchone()[0],'failed')
 def test_explicit_retry_requeues_failed_job(self):
  j=zbr.claim(self.db,'bot'); zbr.finish(self.db,{'id':j['id'],'attempt_id':j['attempt_id'],'exit_code':1,'pi_exit_code':0,'summary':'fail'})
  j=zbr.claim(self.db,'bot'); zbr.finish(self.db,{'id':j['id'],'attempt_id':j['attempt_id'],'exit_code':1,'pi_exit_code':0,'summary':'fail'})
  self.assertEqual(self.db.execute("SELECT status FROM jobs WHERE id=?",(j['id'],)).fetchone()[0],'failed')
  self.assertEqual(zbr.retry_failed(self.db,j['id']),3)
  self.assertEqual(self.db.execute("SELECT status FROM jobs WHERE id=?",(j['id'],)).fetchone()[0],'pending')
 def test_command_builder_uses_sdk_shapes(self):
  self.assertEqual(zbr.command_for({'id':'singleplayer-dev-checks','kind':'test','project':zbr.BATCHES['singleplayer-dev-checks'][1]})[1:3],['run','--project'])
  command=zbr.command_for({'id':'client-build','kind':'build','project':zbr.BATCHES['client-build'][1]})
  self.assertEqual(command[1:4],['build','Client/Client.csproj','-c'])
  self.assertIn('-p:EnableWindowsTargeting=true',command)
  self.assertIn('-p:EnableWindowsTargeting=true',zbr.command_for({'id':'label-rendering-check-build','kind':'build','project':zbr.BATCHES['label-rendering-check-build'][1]}))
 def test_private_token_mode_is_enforced(self):
  p=pathlib.Path(self.tmp.name)/'token'; p.write_text('x'*48); p.chmod(0o644)
  with self.assertRaises(ValueError): zbr.read_token(p)
  p.chmod(0o600); self.assertEqual(zbr.read_token(p),'x'*48)
 def test_manifest_is_allowlisted_and_ten_batches(self):
  rows=zbr.load_manifest(); self.assertEqual(len(rows),10)
  for r in rows: self.assertEqual((r[1],r[2]),zbr.BATCHES[r[0]])
 def test_enqueue_is_idempotent_and_refuses_mixed_source_sha(self):
  self.assertEqual(zbr.enqueue(self.db),9); self.assertEqual(zbr.enqueue(self.db),0)
  count=self.db.execute('SELECT count(*) FROM jobs').fetchone()[0]; self.assertEqual(count,10)
  self.db.execute("UPDATE jobs SET source_sha='deadbeef1234' WHERE id='singleplayer-dev-checks'")
  with self.assertRaises(ValueError): zbr.enqueue(self.db)
 def test_manifest_rejects_command_override(self):
  import json
  path=pathlib.Path(self.tmp.name)/'bad.json'; data=json.loads(zbr.MANIFEST_PATH.read_text()); data['batches'][0]['project']='../../etc/passwd'; path.write_text(json.dumps(data))
  with self.assertRaises(ValueError): zbr.load_manifest(path)

if __name__=='__main__': unittest.main()
