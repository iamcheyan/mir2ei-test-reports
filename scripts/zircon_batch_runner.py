#!/usr/bin/env python3
"""Persistent, allow-listed Zircon batch broker and Pi worker."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, http.server, ipaddress, json, os, pathlib, re, secrets, sqlite3, stat, subprocess, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "plans/zircon/issue-247-batches.json"
DEFAULT_DB = pathlib.Path.home() / ".local/state/zircon-batch-runner/state.sqlite3"
DOTNET = "/workspace/zircon-tools/dotnet/dotnet"
PI = pathlib.Path.home() / ".local/bin/pi"
WORKTREE = pathlib.Path("/workspace/zircon-qa-worktrees/issue247-pilot-20261221")
BATCHES = {
 "singleplayer-dev-checks":("test","Tests/SinglePlayerDevChecks/SinglePlayerDevChecks.csproj"),
 "ground-loot-checks":("test","Tests/GroundLootChecks/GroundLootChecks.csproj"),
 "handheld-actions-checks":("test","Tests/HandheldActionsChecks/HandheldActionsChecks.csproj"),
 "server-library-build":("build","ServerLibrary/ServerLibrary.csproj"),
 "server-core-build":("build","ServerCore/ServerCore.csproj"),
 "client-build":("build","Client/Client.csproj"),
 "godot-client-build":("build","GodotClient/ZirconClient.csproj"),
 "rendering-core-build":("build","RenderingCore/RenderingCore.csproj"),
 "rendering-cache-check-build":("build","Tools/RenderingCacheChecks/RenderingCacheChecks.csproj"),
 "label-rendering-check-build":("build","Tools/LabelRenderingChecks/LabelRenderingChecks.csproj"),
 "rendering-cache-check-build":("build","Tools/RenderingCacheChecks/RenderingCacheChecks.csproj"),
 "label-rendering-check-build":("build","Tools/LabelRenderingChecks/LabelRenderingChecks.csproj"),
}
SCHEMA="""CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,kind TEXT NOT NULL,project TEXT NOT NULL,source_sha TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('pending','running','done','failed','stalled')),attempts INTEGER NOT NULL DEFAULT 0,attempt_id TEXT,started_at TEXT,updated_at TEXT NOT NULL,exit_code INTEGER,pi_exit_code INTEGER,summary TEXT NOT NULL DEFAULT '',lease_seconds INTEGER NOT NULL,max_attempts INTEGER NOT NULL,result_hash TEXT); CREATE INDEX IF NOT EXISTS jobs_order ON jobs(status,id);"""
def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
def read_token(path):
 p=pathlib.Path(path); st=p.stat()
 if not p.is_file() or st.st_mode & 0o077: raise ValueError('token file must be private (0600)')
 token=p.read_text().strip()
 if len(token)<40: raise ValueError('token too short')
 return token
def db_open(path):
 p=pathlib.Path(path); p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 if stat.S_IMODE(p.parent.stat().st_mode)&0o077: raise ValueError('database directory must be private (0700)')
 db=sqlite3.connect(p,timeout=10,isolation_level=None); db.row_factory=sqlite3.Row; db.execute('PRAGMA journal_mode=WAL'); db.execute('PRAGMA synchronous=FULL'); db.executescript(SCHEMA); os.chmod(p,0o600); return db
def load_manifest(path=MANIFEST_PATH):
 d=json.loads(pathlib.Path(path).read_text()); out=[]
 if not isinstance(d,dict) or d.get('version')!=1 or not re.fullmatch(r'[0-9a-f]{12,40}',str(d.get('source_sha',''))): raise ValueError('bad manifest')
 for x in d.get('batches',[]):
  if not isinstance(x,dict) or x.get('id') not in BATCHES: raise ValueError('unknown batch')
  k,p=BATCHES[x['id']]
  if (x.get('kind'),x.get('project'))!=(k,p): raise ValueError('command mismatch')
  out.append((x['id'],k,p,d['source_sha'],int(x.get('lease_seconds',900)),int(x.get('max_attempts',2))))
 if len({x[0] for x in out})!=len(out): raise ValueError('duplicate id')
 return out
def enqueue(db):
 rows=load_manifest(); existing=db.execute('SELECT DISTINCT source_sha FROM jobs').fetchall()
 if existing and any(r['source_sha']!=rows[0][3] for r in existing): raise ValueError('database belongs to another source SHA; use a new run database')
 stamp=now(); n=0
 for r in rows: n+=db.execute("INSERT OR IGNORE INTO jobs(id,kind,project,source_sha,status,updated_at,lease_seconds,max_attempts) VALUES(?,?,?,?,'pending',?,?,?)",(*r[:4],stamp,*r[4:])).rowcount
 return n
def expire(db):
 for r in db.execute("SELECT * FROM jobs WHERE status='running'").fetchall():
  if time.time()-dt.datetime.fromisoformat(r['started_at']).timestamp()>r['lease_seconds']:
   db.execute("UPDATE jobs SET status=?,updated_at=?,summary='worker lease expired' WHERE id=? AND status='running'",('pending' if r['attempts']<r['max_attempts'] else 'stalled',now(),r['id']))
def claim(db,worker):
 if not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',worker): raise ValueError('bad worker')
 expire(db); db.execute('BEGIN IMMEDIATE')
 try:
  r=db.execute("SELECT * FROM jobs WHERE status='pending' ORDER BY id LIMIT 1").fetchone()
  if r is None: db.execute('COMMIT'); return None
  aid=secrets.token_hex(16); stamp=now(); db.execute("UPDATE jobs SET status='running',attempts=attempts+1,attempt_id=?,started_at=?,updated_at=?,summary=? WHERE id=?",(aid,stamp,stamp,'claimed by '+worker,r['id'])); db.execute('COMMIT')
  return {'id':r['id'],'attempt_id':aid,'kind':r['kind'],'project':r['project'],'source_sha':r['source_sha']}
 except: db.execute('ROLLBACK'); raise
def finish(db,d):
 if not isinstance(d,dict) or set(d)!={'id','attempt_id','exit_code','pi_exit_code','summary'}: raise ValueError('bad schema')
 if d['id'] not in BATCHES or not re.fullmatch(r'[a-f0-9]{32}',str(d['attempt_id'])) or type(d['exit_code']) is not int or type(d['pi_exit_code']) is not int or not isinstance(d['summary'],str) or len(d['summary'])>2000: raise ValueError('bad result')
 r=db.execute('SELECT * FROM jobs WHERE id=?',(d['id'],)).fetchone()
 if r is None: raise ValueError('unknown batch')
 h=hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()
 if r['status'] in ('done','failed') and r['attempt_id']==d['attempt_id']: return r['result_hash']==h
 if r['status']!='running' or r['attempt_id']!=d['attempt_id']: raise ValueError('stale attempt')
 ok=d['exit_code']==0 and d['pi_exit_code']==0; state='done' if ok else ('pending' if r['attempts']<r['max_attempts'] else 'failed')
 db.execute('UPDATE jobs SET status=?,updated_at=?,exit_code=?,pi_exit_code=?,summary=?,result_hash=? WHERE id=?',(state,now(),d['exit_code'],d['pi_exit_code'],d['summary'],h,d['id'])); return True
def retry_failed(db,batch_id):
 if batch_id not in BATCHES: raise ValueError('unknown batch')
 r=db.execute('SELECT status,attempts,max_attempts FROM jobs WHERE id=?',(batch_id,)).fetchone()
 if r is None or r['status']!='failed': raise ValueError('only failed jobs can be explicitly retried')
 db.execute("UPDATE jobs SET status='pending',max_attempts=attempts+1,updated_at=? WHERE id=?",(now(),batch_id))
 return r['attempts']+1
def command_for(j):
 if j['id'] not in BATCHES or BATCHES[j['id']]!=(j['kind'],j['project']): raise ValueError('not allow-listed')
 command=[DOTNET,'run','--project',j['project'],'-c','Release'] if j['kind']=='test' else [DOTNET,'build',j['project'],'-c','Release','-p:EnableWindowsTargeting=true']
 return command
def run_pi(j,timeout,worktree):
 head=subprocess.run(['git','rev-parse','--short=12','HEAD'],cwd=worktree,capture_output=True,text=True,check=True).stdout.strip()
 dirty=subprocess.run(['git','status','--porcelain=v1'],cwd=worktree,capture_output=True,text=True,check=True).stdout
 if head!=j['source_sha'] or dirty: raise ValueError('worktree not clean at claimed SHA')
 exact=' '.join(command_for(j)); prompt=f"Issue #247 batch {j['id']}. Run exactly this reviewed command using Bash: {exact}. Do not edit, stage, commit, push, access live services/databases, or run anything else. Report the command exit code and concise result."
 p=subprocess.run([PI,'--provider','tuzi','--model','gpt-6.1-terra','--thinking','off','--print','--no-session','--no-mcp','--no-extensions','--tools','bash',prompt],cwd=worktree,capture_output=True,text=True,timeout=timeout)
 s=(p.stdout+'\n'+p.stderr).strip()[-1800:]; m=re.search(r'(?:exit code|exit status)\D{0,12}(\d+)',s,re.I); code=int(m.group(1)) if m else (0 if p.returncode==0 and re.search(r'\bpassed\b|\bPASS\b|build succeeded',s,re.I) else 1)
 return {'exit_code':code,'pi_exit_code':p.returncode,'summary':s or 'Pi returned no summary'}
class H(http.server.BaseHTTPRequestHandler):
 dbpath=token=peer=None
 def log_message(self,*a): pass
 def version_string(self): return 'ZirconBatchBroker'
 def auth(self): return secrets.compare_digest(self.headers.get('Authorization',''),'Bearer '+self.token) and (self.peer is None or self.client_address[0]==self.peer)
 def reply(self,n,x):
  b=json.dumps(x,separators=(',',':')).encode(); self.send_response(n); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
 def do_GET(self):
  if self.path!='/v1/claim': self.send_error(404); return
  if not self.auth(): self.send_error(401); return
  try:
   db=db_open(self.dbpath)
   try: j=claim(db,self.headers.get('X-Worker','grok-bot'))
   finally: db.close()
   self.reply(200,{'job':j})
  except Exception: self.send_error(400)
 def do_POST(self):
  if self.path!='/v1/result': self.send_error(404); return
  if not self.auth(): self.send_error(401); return
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 1<=n<=8192: raise ValueError()
   db=db_open(self.dbpath)
   try: ok=finish(db,json.loads(self.rfile.read(n)))
   finally: db.close()
   self.reply(202 if ok else 409,{'accepted':ok})
  except Exception: self.send_error(400)
def serve(a):
 ip=ipaddress.ip_address(a.listen)
 if ip not in ipaddress.ip_network('100.64.0.0/10'): raise SystemExit('broker must bind a Tailscale IPv4 address')
 if ipaddress.ip_address(a.peer) not in ipaddress.ip_network('100.64.0.0/10'): raise SystemExit('peer must be on Tailscale IPv4')
 H.dbpath=a.db; H.token=read_token(a.token_file); H.peer=a.peer
 db=db_open(a.db)
 try: enqueue(db)
 finally: db.close()
 http.server.ThreadingHTTPServer((a.listen,a.port),H).serve_forever()
def worker(a):
 token=read_token(a.token_file); base=a.url.rstrip('/')
 while True:
  req=urllib.request.Request(base+'/v1/claim',headers={'Authorization':'Bearer '+token,'X-Worker':a.worker})
  try:
   with urllib.request.urlopen(req,timeout=20) as r: j=json.load(r)['job']
  except Exception as e: print('claim failed:',type(e).__name__,flush=True); time.sleep(a.poll); continue
  if not j:
   if a.once:return 0
   time.sleep(a.poll); continue
  try:
   if j['source_sha']!=a.source_sha: raise ValueError('manifest source SHA mismatch')
   result=run_pi(j,a.pi_timeout,pathlib.Path(a.worktree))
  except subprocess.TimeoutExpired: result={'exit_code':124,'pi_exit_code':124,'summary':'Pi timeout'}
  except Exception as e: result={'exit_code':125,'pi_exit_code':0,'summary':'worker validation error: '+type(e).__name__}
  payload={'id':j['id'],'attempt_id':j['attempt_id'],**result}; req=urllib.request.Request(base+'/v1/result',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'},method='POST')
  sent=False
  for k in range(3):
   try:
    with urllib.request.urlopen(req,timeout=20) as r: print(j['id'],r.status,result['exit_code'],flush=True); sent=True; break
   except Exception as e:
    if k==2: print('callback failed:',type(e).__name__,flush=True)
    else: time.sleep(2**k)
  if a.once:return 0

def main():
 p=argparse.ArgumentParser(); p.add_argument('--db',default=str(DEFAULT_DB)); q=p.add_subparsers(dest='action',required=True); q.add_parser('enqueue'); q.add_parser('status')
 t=q.add_parser('init-token'); t.add_argument('--token-file',required=True)
 rr=q.add_parser('retry'); rr.add_argument('batch_id')
 s=q.add_parser('serve'); s.add_argument('--listen',required=True); s.add_argument('--port',type=int,default=18948); s.add_argument('--token-file',required=True); s.add_argument('--peer',required=True)
 w=q.add_parser('worker'); w.add_argument('--url',required=True); w.add_argument('--token-file',required=True); w.add_argument('--worker',default='grok-bot'); w.add_argument('--poll',type=int,default=15); w.add_argument('--pi-timeout',type=int,default=900); w.add_argument('--source-sha',required=True); w.add_argument('--worktree',default=str(WORKTREE)); w.add_argument('--once',action='store_true')
 a=p.parse_args()
 if a.action=='init-token':
  f=pathlib.Path(a.token_file); f.parent.mkdir(mode=0o700,parents=True,exist_ok=True); os.chmod(f.parent,0o700); fd=os.open(f,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'w') as x:x.write(secrets.token_urlsafe(48)+'\n')
  print('token created; value not displayed'); return 0
 db=db_open(a.db)
 if a.action=='enqueue': print('enqueued',enqueue(db))
 elif a.action=='retry': print('retry attempt',retry_failed(db,a.batch_id))
 elif a.action=='status':
  for r in db.execute('SELECT id,status,attempts,exit_code,summary FROM jobs ORDER BY id'):print(json.dumps(dict(r),ensure_ascii=False))
 elif a.action=='serve':serve(a)
 elif a.action=='worker':return worker(a)
 return 0
if __name__=='__main__':raise SystemExit(main() or 0)
