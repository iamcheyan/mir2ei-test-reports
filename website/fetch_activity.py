"""Fetch recent public Zircon branch tips named by GitHub PushEvents."""
import json
import subprocess
import sys
from urllib.request import Request, urlopen

API = "https://api.github.com/repos/iamcheyan/Zircon-Godot/events?per_page=50"
REMOTE = "https://github.com/iamcheyan/Zircon-Godot.git"
PREFIX = "refs/remotes/activity/zircon-pushes"

try:
    request = Request(API, headers={"Accept": "application/vnd.github+json", "User-Agent": "MIR2EI-QA-dashboard"})
    with urlopen(request, timeout=20) as response:
        events = json.load(response)
    branches = []
    for event in events:
        if event.get("type") != "PushEvent":
            continue
        ref = event.get("payload", {}).get("ref", "")
        if not ref.startswith("refs/heads/") or ref in branches:
            continue
        branch = ref.removeprefix("refs/heads/")
        if subprocess.run(["git", "check-ref-format", "--branch", branch], capture_output=True).returncode:
            continue
        branches.append(ref)
        if len(branches) == 8:
            break
    refspecs = [f"+{ref}:{PREFIX}/{ref.removeprefix('refs/heads/')}" for ref in branches]
    if refspecs:
        subprocess.run(["git", "fetch", "--no-tags", "--depth=8", REMOTE, *refspecs], check=True)
    print(f"Fetched recent public client branch tips: {len(refspecs)}")
except Exception as error:
    # The separately fetched default branch remains available if public events are unavailable.
    print(f"Public branch activity unavailable; using default branch history ({type(error).__name__}).", file=sys.stderr)
