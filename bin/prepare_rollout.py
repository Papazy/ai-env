#!/usr/bin/env python3
"""Prepare exact before/after files for owner review; no profile writes or apply mode."""
import json
import os
import stat
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import adapters
import environment_scan as scanner

ROOT=Path(__file__).resolve().parents[1]
PRIMARY={'claude':'claude','codex':'codex-acc-2','opencode':'opencode'}


def build(root,home,environ=None):
    profiles=scanner.discover(home,os.environ if environ is None else environ)
    allowed=set()
    for agent,label,base in profiles:
        if agent in ('claude','codex','opencode'):
            path=base/('CLAUDE.md' if agent=='claude' else 'AGENTS.md')
            if path.absolute()==path.resolve():allowed.add(path.absolute())
    groups={};deferred=[]
    for agent,label,base in profiles:
        if agent=='antigravity':
            deferred.append(dict(profile=label,reason='installation/version unverified'));continue
        path=base/('CLAUDE.md' if agent=='claude' else 'AGENTS.md');target=path.resolve()
        if not base.is_dir() or target not in allowed or not target.is_relative_to(home.resolve()):
            deferred.append(dict(profile=label,reason='unavailable namespace or unexpected shared target'));continue
        group=groups.setdefault(str(target),dict(agent=agent,profiles=[],target=str(target),aliases=[]))
        if group['agent']!=agent:raise ValueError('Cross-agent physical instruction alias needs manual review')
        group['profiles'].append(label);group['aliases'].append(str(path))
    rows=[]
    for group in groups.values():
        if PRIMARY.get(group['agent']) in group['profiles']:continue
        path=Path(group['target']);exists=path.exists()
        if exists and (not path.is_file() or path.stat().st_nlink!=1):raise ValueError('Unexpected instruction file type or hard link')
        before=path.read_bytes() if exists else b''
        if adapters.BEGIN in before or adapters.END in before:raise ValueError('Unapproved target already contains a managed block')
        after=before+adapters.block(group['agent'],root)
        rows.append(dict(**group,operation='append' if exists else 'create',
                         before=adapters.sha(before) if exists else None,after=adapters.sha(after),
                         mode=stat.S_IMODE(path.stat().st_mode) if exists else 0o600,
                         rollback='restore original bytes/mode after after-hash check' if exists else 'remove created file only after after-hash check',
                         _before=before,_after=after))
    rows.sort(key=lambda x:x['target'])
    plain=[{k:v for k,v in r.items() if not k.startswith('_')} for r in rows]
    plan=dict(approval_status='pending',root=str(root),home=str(home),entries=plain,deferred=deferred,
              profile_writes=0,activation='No apply mode; owner approval and a reviewed executor are required',
              capability_rollout='Instruction entry points only. Skills and MCP need separate selection/approval.')
    plan['plan_id']=adapters.sha(json.dumps(plan,sort_keys=True).encode())
    return plan,rows


def verify_sources(plan):
    """Refuse stale proposals, including changed alias relationships or permissions."""
    for row in plan['entries']:
        path=Path(row['target'])
        if any(Path(alias).resolve()!=path for alias in row['aliases']):raise ValueError('Shared target changed since planning')
        if row['before'] is None:
            if path.exists():raise ValueError('Previously absent target now exists')
        elif not path.is_file() or adapters.sha(path.read_bytes())!=row['before'] or stat.S_IMODE(path.stat().st_mode)!=row['mode']:
            raise ValueError('Instruction content or permissions changed since planning')
    return True


def stage(root,home,environ=None):
    plan,rows=build(root,home,environ)
    verify_sources(plan)
    folder=root/'adapters/private/rollout'/plan['plan_id']
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    changed=0
    for index,row in enumerate(rows):
        for suffix,key in [('before','_before'),('after','_after')]:
            if suffix=='before' and row['before'] is None:continue
            path=folder/(str(index)+'.'+suffix);data=row[key]
            if not path.exists() or path.read_bytes()!=data:adapters.atomic(path,data);changed+=1
    path=folder/'plan.json';data=(json.dumps(plan,indent=2)+'\n').encode()
    if not path.exists() or path.read_bytes()!=data:adapters.atomic(path,data)
    return dict(plan_id=plan['plan_id'],physical_targets=len(rows),namespaces=sum(len(r['profiles']) for r in rows),
                deferred=len(plan['deferred']),staged_files_changed=changed,profile_writes=0,approval_status='pending')


if __name__=='__main__':
    os.umask(0o077)
    print(json.dumps(stage(ROOT,Path.home()),indent=2))
