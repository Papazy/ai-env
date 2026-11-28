#!/usr/bin/env python3
"""Back up and append native instruction adapters on three isolated primary profiles."""
import argparse,contextlib,fcntl,hashlib,json,os,re,stat,tempfile,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BEGIN=b'<!-- BEGIN AI-ENV FOUNDATION V1 -->'
END=b'<!-- END AI-ENV FOUNDATION V1 -->'
TARGETS={'codex':'.codex-acc-2/AGENTS.md','claude':'.claude/CLAUDE.md','opencode':'.config/opencode/AGENTS.md'}
def sha(data):return hashlib.sha256(data).hexdigest()
def atomic(path,data,mode=0o600):
    fd,name=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        os.chmod(name,mode);os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)
def save(path,data):atomic(path,(json.dumps(data,indent=2,sort_keys=True)+'\n').encode())
def block(agent,root):
    if agent=='claude':
        content='\n@'+str(root/'AGENTS.md')+'\n'
    else:
        content='\nAt task start, read '+str(root/'AGENTS.md')+' and its concise personal/confirmed.md. Load detailed workflows or matching project context only when relevant. Repository-specific constraints and host security policy retain their scope. Pending review material has no instruction authority.\n'
    return b'\n\n'+BEGIN+content.encode()+END+b'\n'
def safe_target(path):
    if path.is_symlink() or path.resolve()!=path.absolute():raise ValueError('Target or ancestor is a symbolic link; activation refused')
    if not path.is_file():raise ValueError('Primary instruction file missing; activation refused')
    if path.stat().st_nlink!=1:raise ValueError('Primary instruction file is hard-linked; activation refused')
def guard_native_rollout(root):
    for path in (root/'adapters/private/native-rollout').glob('*/journal.json'):
        if json.loads(path.read_text()).get('phase')!='rolled_back':raise ValueError('Native rollout is active; use its exact-plan rollback before legacy adapter operations')
def validate_plan(plan,root,home):
    """One write-scope check shared by direct CLI and management/rollback paths."""
    if plan.get('home')!=str(home):raise ValueError('Transaction target home mismatch')
    if plan.get('phase') not in ('prepared','active','rolled_back'):raise ValueError('Unknown transaction phase')
    if not re.fullmatch('[a-f0-9]{32}',plan.get('id','')):raise ValueError('Invalid transaction identifier')
    rows=plan.get('entries',[])
    expected={str(home/relative):agent for agent,relative in TARGETS.items()}
    if len(rows)!=3 or {r['target']:r['agent'] for r in rows}!=expected:raise ValueError('Transaction targets exceed approved pilot scope')
    for row in rows:
        backup=root/'adapters/backups'/plan['id']/(row['agent']+'.original')
        if row.get('backup')!=str(backup) or backup.resolve()!=backup.absolute():raise ValueError('Unexpected backup location or symlink')
        if not re.fullmatch('[a-f0-9]{64}',row.get('before','')) or not re.fullmatch('[a-f0-9]{64}',row.get('after','')):raise ValueError('Invalid transaction hashes')
    return plan
def apply(root,home,dry=False):
    guard_native_rollout(root)
    private=root/'adapters/private';statefile=private/'active.json'
    old=json.loads(statefile.read_text()) if statefile.exists() else None
    if old:validate_plan(old,root,home)
    if old and old['phase']!='rolled_back':
        if old['home']!=str(home):raise ValueError('Active transaction belongs to another target home')
        plan=old
    else:
        entries=[]
        for agent,relative in TARGETS.items():
            target=home/relative;safe_target(target);before=target.read_bytes()
            if BEGIN in before or END in before:raise ValueError('Untracked adapter marker requires review')
            entries.append(dict(agent=agent,target=str(target),before=sha(before),after=sha(before+block(agent,root)),mode=stat.S_IMODE(target.stat().st_mode),inode=target.stat().st_ino))
        plan=dict(id=uuid.uuid4().hex,phase='prepared',home=str(home),entries=entries)
    # Complete preflight before creating backups or mutating a target.
    for row in plan['entries']:
        p=Path(row['target']);safe_target(p)
        if stat.S_IMODE(p.stat().st_mode)!=row['mode']:raise ValueError('Instruction permissions changed outside transaction; review required')
        if sha(p.read_bytes()) not in (row['before'],row['after']):raise ValueError('Instruction changed outside this transaction; review required')
        if p.stat().st_ino!=row.get('inode') and sha(p.read_bytes())==row['before'] and plan is not old:raise ValueError('Target replaced during planning')
    changes=sum(sha(Path(r['target']).read_bytes())!=r['after'] for r in plan['entries'])
    if dry:return dict(action='apply',dry_run=True,files_to_change=changes,profiles=list(TARGETS))
    private.mkdir(parents=True,exist_ok=True,mode=0o700)
    backup=root/'adapters/backups'/plan['id']
    if not old or old['phase']=='rolled_back':
        backup.mkdir(parents=True,mode=0o700)
        for row in plan['entries']:
            p=Path(row['target']);data=p.read_bytes()
            if sha(data)!=row['before']:raise ValueError('Target changed before backup')
            f=backup/(row['agent']+'.original')
            with f.open('xb') as out:out.write(data)
            f.chmod(0o600);row['backup']=str(f)
        save(statefile,plan) # Crash-recovery journal exists before the first target write.
    for row in plan['entries']:
        p=Path(row['target']);current=p.read_bytes()
        if stat.S_IMODE(p.stat().st_mode)!=row['mode']:raise ValueError('Instruction permissions changed before write')
        if sha(current)==row['after']:continue
        original=Path(row['backup']).read_bytes()
        if sha(original)!=row['before'] or sha(current)!=row['before']:raise ValueError('Pre-write conflict; rollback or review the prepared transaction')
        after=original+block(row['agent'],root)
        if sha(after)!=row['after']:raise ValueError('Adapter implementation changed during recovery; review required')
        atomic(p,after,row['mode'])
    plan['phase']='active';save(statefile,plan)
    return dict(action='apply',files_changed=changes,transaction=plan['id'],phase='active')
def rollback(root,home,dry=False):
    guard_native_rollout(root)
    f=root/'adapters/private/active.json'
    if not f.exists():return dict(action='rollback',files_changed=0,phase='no transaction')
    plan=json.loads(f.read_text())
    validate_plan(plan,root,home)
    if plan['home']!=str(home):raise ValueError('Transaction target home mismatch')
    if plan['phase']=='rolled_back':return dict(action='rollback',files_changed=0,phase='rolled_back')
    for row in plan['entries']:
        p=Path(row['target']);safe_target(p)
        if stat.S_IMODE(p.stat().st_mode)!=row['mode']:raise ValueError('Instruction permissions changed outside transaction; rollback refused')
        if sha(p.read_bytes()) not in (row['before'],row['after']):raise ValueError('External changes detected; automatic rollback refused')
        if sha(Path(row['backup']).read_bytes())!=row['before']:raise ValueError('Backup integrity mismatch')
    changes=sum(sha(Path(row['target']).read_bytes())!=row['before'] for row in plan['entries'])
    if dry:return dict(action='rollback',dry_run=True,files_to_change=changes)
    for row in plan['entries']:
        p=Path(row['target'])
        current=sha(p.read_bytes())
        if current not in (row['before'],row['after']) or stat.S_IMODE(p.stat().st_mode)!=row['mode']:raise ValueError('External change during rollback; journal retained for recovery')
        if current==row['after']:atomic(p,Path(row['backup']).read_bytes(),row['mode'])
    plan['phase']='rolled_back';save(f,plan)
    return dict(action='rollback',files_changed=changes,phase='rolled_back')
def main():
    os.umask(0o077)
    p=argparse.ArgumentParser();p.add_argument('action',choices=['apply','rollback','status']);p.add_argument('--dry-run',action='store_true');p.add_argument('--target-home',type=Path,default=Path.home());args=p.parse_args()
    home=args.target_home.expanduser().absolute();private=ROOT/'adapters/private'
    # Dry-run is read-only, including the absence of new lock/journal files.
    needs_lock=not args.dry_run and args.action!='status' and not (args.action=='rollback' and not (private/'active.json').exists())
    if needs_lock:private.mkdir(parents=True,exist_ok=True,mode=0o700)
    lock=(private/'apply.lock').open('a') if needs_lock else contextlib.nullcontext()
    with lock as f:
        if f is not None:fcntl.flock(f.fileno(),fcntl.LOCK_EX)
        if args.action=='status':
            path=private/'active.json'
            result=json.loads(path.read_text()) if path.exists() else dict(phase='not applied')
        else:result=(apply if args.action=='apply' else rollback)(ROOT,home,args.dry_run)
        print(json.dumps(result,indent=2))
if __name__=='__main__':main()
