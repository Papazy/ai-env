#!/usr/bin/env python3
"""Exact-plan native context rollout. No providers, permissions or MCP writes."""
import argparse
import contextlib
import fcntl
import json
import os
import stat
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import adapters
import environment_scan as scanner
import native_context as native

ROOT=Path(__file__).resolve().parents[1]
STORAGE='adapters/private/native-rollout'


def implementation_hashes():
    return {name:adapters.sha((Path(__file__).parent/name).read_bytes()) for name in ('rollout.py','native_context.py','adapters.py')}


def fingerprint(plan):
    return adapters.sha(json.dumps({k:v for k,v in plan.items() if k!='id'},sort_keys=True,separators=(',',':')).encode())


def snapshot(path):
    if path.is_symlink():return dict(kind='symlink',link=os.readlink(path))
    if not path.exists():return dict(kind='absent')
    if not path.is_file() or path.stat().st_nlink!=1:raise ValueError('Non-regular or hard-linked target requires review')
    return dict(kind='file',sha256=adapters.sha(path.read_bytes()),mode=stat.S_IMODE(path.stat().st_mode))


def no_link_parents(path,home):
    if not path.is_absolute() or not path.is_relative_to(home) or path==home:raise ValueError('Target outside selected home')
    if path.parent.resolve()!=path.parent.absolute():raise ValueError('Symlinked target parent requires review')


def known_managed(root,path,current):
    for journal in (root/STORAGE).glob('*/journal.json'):
        state=json.loads(journal.read_text())
        if state.get('phase') in ('prepared','active'):
            old=json.loads((journal.parent/'plan.json').read_text())
            if fingerprint(old)!=old.get('id'):raise ValueError('Previous plan integrity failure')
            if any(r['target']==str(path) and r['after']==current for r in old['entries']):return True
    return False


def plan(root,home,selected=None,environ=None):
    root=root.resolve();home=home.resolve();generated=native.generate(root)
    discovered=scanner.discover(home,os.environ if environ is None else environ)
    eligible={label:(agent,base) for agent,label,base in discovered if agent in ('claude','codex','opencode') and base.is_dir()}
    selected=sorted(eligible) if selected is None else sorted(set(selected))
    if not selected or set(selected)-set(eligible):raise ValueError('Select existing discovered profile IDs')
    groups={};profiles=[]
    # Only resolve aliases to independently discovered real native targets.
    real_targets={str((base/('CLAUDE.md' if agent=='claude' else 'AGENTS.md')).absolute()) for agent,base in eligible.values() if base.resolve()==base.absolute()}
    for label in selected:
        agent,base=eligible[label];alias=base/('CLAUDE.md' if agent=='claude' else 'AGENTS.md');target=alias.resolve()
        no_link_parents(target,home)
        if str(target) not in real_targets:raise ValueError('Instruction alias points outside known profile instructions')
        profiles.append(dict(id=label,agent=agent,root=str(base),instruction_alias=str(alias),instruction_target=str(target)))
        group=groups.setdefault(str(target),dict(role='instruction',target=str(target),profiles=[],aliases=[]))
        group['profiles'].append(label);group['aliases'].append(str(alias))
    # Include every affected alias, not just selected IDs, in approval scope.
    for label,(agent,base) in eligible.items():
        alias=base/('CLAUDE.md' if agent=='claude' else 'AGENTS.md')
        target=str(alias.resolve())
        if target in groups:
            if str(alias) not in groups[target]['aliases']:groups[target]['aliases'].append(str(alias))
            if label not in groups[target]['profiles']:groups[target]['profiles'].append(label)
    entries=[];payloads={}
    def add(row,after):
        path=Path(row['target']);no_link_parents(path,home)
        before=snapshot(path)
        if row['role']!='skill-alias' and before['kind']=='symlink':raise ValueError('Managed file cannot be a symlink')
        row.update(before=before,after=after)
        if before!=after:entries.append(row)
    for row in groups.values():
        path=Path(row['target']);before=snapshot(path)
        raw=path.read_bytes() if before['kind']=='file' else b''
        result=native.replace_block(raw,generated['global_block'])
        digest=adapters.sha(result);payloads[digest]=result
        add(row,dict(kind='file',sha256=digest,mode=before.get('mode',0o600)))
    # One shared physical skill set; native Claude paths are aliases to it.
    # OpenCode can see both discovery paths, but they resolve to identical bytes.
    for name,data in generated['skills'].items():
        shared=home/'.agents/skills'/name/'SKILL.md';digest=adapters.sha(data);payloads[digest]=data
        current=snapshot(shared)
        if current['kind']!='absent' and (current.get('sha256')!=digest or current['kind']!='file') and not known_managed(root,shared,current):
            raise ValueError('Existing unmanaged shared skill collision; no overwrite')
        add(dict(role='shared-skill',target=str(shared),name=name),dict(kind='file',sha256=digest,mode=snapshot(shared).get('mode',0o600)))
    for profile in profiles:
        if profile['agent']!='claude':continue
        for name in generated['skills']:
            target=Path(profile['root'])/'skills'/name
            before=snapshot(target)
            if before['kind']=='file' or target.exists() and not target.is_symlink():raise ValueError('Existing native skill directory collision; no overwrite')
            add(dict(role='skill-alias',target=str(target),name=name,profile=profile['id']),dict(kind='symlink',link=str(home/'.agents/skills'/name)))
    # Existing ai-env skill names outside managed destinations require a decision.
    expected={str(home/'.agents/skills'/name/'SKILL.md') for name in generated['skills']}
    expected.update(str(Path(p['root'])/'skills'/name/'SKILL.md') for p in profiles if p['agent']=='claude' for name in generated['skills'])
    collisions=[]
    roots={home/'.agents/skills',home/'.claude/skills',home/'.config/opencode/skills'}
    roots.update(Path(p['root'])/'skills' for p in profiles if p['agent']=='claude')
    for base in roots:
        for name in generated['skills']:
            path=base/name/'SKILL.md'
            if path.exists() and str(path) not in expected and path.resolve()!=home/'.agents/skills'/name/'SKILL.md':collisions.append(str(path))
    if collisions:raise ValueError('Duplicate native skill definitions require owner selection')
    directories=set()
    for row in entries:
        parent=Path(row['target']).parent
        while not parent.exists():directories.add(str(parent));parent=parent.parent
    result=dict(version=1,root=str(root),home=str(home),implementation=implementation_hashes(),profiles=profiles,entries=sorted(entries,key=lambda x:(x['role']=='skill-alias',x['target'])),directories_to_create=sorted(directories),
                sources=generated['sources'],permission_changes=[],MCP_changes=[],
                shared_scope='HOME/.agents/skills is discoverable across Codex and compatible agents, not only selected profiles',
                discovery_note='Claude default aliases and shared skills may be scanned through two OpenCode paths; one physical source, runtime catalog deduplication unverified',
                deferred=[label for agent,label,base in discovered if agent=='antigravity'],
                approval='Pending exact-plan owner approval; no activation inferred from discovery')
    result['id']=fingerprint(result)
    return result,payloads


def folder_for(root,ident):
    import re
    if not re.fullmatch('[a-f0-9]{64}',ident):raise ValueError('Invalid plan ID')
    return root/STORAGE/ident


def stage(root,home,selected=None,environ=None):
    data,payloads=plan(root,home,selected,environ)
    folder=folder_for(root,data['id']);folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    for digest,raw in payloads.items():
        path=folder/(digest+'.payload')
        if not path.exists():adapters.atomic(path,raw)
        elif adapters.sha(path.read_bytes())!=digest:raise ValueError('Staged payload integrity failure')
    path=folder/'plan.json'
    if not path.exists():adapters.save(path,data)
    elif json.loads(path.read_text())!=data:raise ValueError('Staged plan changed')
    return data


def load(root,ident):
    folder=folder_for(root,ident)
    if folder.resolve()!=folder.absolute() or (folder/'plan.json').is_symlink():raise ValueError('Unexpected plan storage symlink')
    data=json.loads((folder/'plan.json').read_text())
    if data.get('id')!=ident or fingerprint(data)!=ident or data.get('root')!=str(root.resolve()):raise ValueError('Plan integrity/root mismatch')
    if data.get('permission_changes') or data.get('MCP_changes'):raise ValueError('This executor cannot change permissions or MCP')
    home=Path(data['home']);targets=set();profiles=data['profiles']
    for row in data['entries']:
        path=Path(row['target']);no_link_parents(path,home)
        if str(path) in targets:raise ValueError('Duplicate write target')
        targets.add(str(path))
        if row['role']=='instruction':
            if str(path) not in {p['instruction_target'] for p in profiles} or path.name not in ('CLAUDE.md','AGENTS.md'):raise ValueError('Unexpected instruction target')
        elif row['role']=='shared-skill':
            if row['name'] not in native.SKILLS or path!=home/'.agents/skills'/row['name']/'SKILL.md':raise ValueError('Unexpected shared skill target')
        elif row['role']=='skill-alias':
            profile=next((p for p in profiles if p['id']==row['profile'] and p['agent']=='claude'),None)
            if not profile or row['name'] not in native.SKILLS or path!=Path(profile['root'])/'skills'/row['name']:raise ValueError('Unexpected native alias target')
            if row['after']!=dict(kind='symlink',link=str(home/'.agents/skills'/row['name'])):raise ValueError('Unexpected alias destination')
        else:raise ValueError('Unsupported managed target role')
        if row['after']['kind']=='file':
            payload=folder/(row['after']['sha256']+'.payload')
            if payload.is_symlink():raise ValueError('Staged payload symlink refused')
            if adapters.sha(payload.read_bytes())!=row['after']['sha256']:raise ValueError('Payload integrity failure')
    return data,folder


def check_aliases(data):
    for row in data['entries']:
        if row['role']=='instruction':
            for alias in row['aliases']:
                if Path(alias).resolve()!=Path(row['target']):raise ValueError('Physical instruction alias changed')


def journal_integrity(data,folder):
    path=folder/'journal.json'
    if not path.exists():return None
    if path.is_symlink():raise ValueError('Unexpected recovery journal symlink')
    journal=json.loads(path.read_text())
    if journal.get('plan_id')!=data['id'] or journal.get('phase') not in ('prepared','active','rolled_back','rolling_back'):raise ValueError('Recovery journal mismatch')
    if journal.get('approval',{}).get('exact_plan_id')!=data['id']:raise ValueError('Recovery journal approval mismatch')
    allowed_directories=set()
    for row in data['entries']:
        parent=Path(row['target']).parent
        while parent!=Path(data['home']):allowed_directories.add(str(parent));parent=parent.parent
    if any(x not in allowed_directories for x in journal.get('created_directories',[])):raise ValueError('Unexpected rollback directory')
    for index,row in enumerate(data['entries']):
        if row['before']['kind']=='file':
            backup=folder/(str(index)+'.before')
            if backup.is_symlink() or adapters.sha(backup.read_bytes())!=row['before']['sha256']:raise ValueError('Original backup integrity failure')
    return journal


def mutate(root,ident,action,dry=False,approve=None):
    data,folder=load(root,ident);home=Path(data['home']);check_aliases(data)
    journal=journal_integrity(data,folder)
    if action=='apply':
        if approve!=ident:raise ValueError('Apply requires explicit --approve with the exact reviewed plan ID')
        if data.get('implementation')!=implementation_hashes():raise ValueError('Rollout implementation changed; prepare and approve a new plan')
        # Canonical edits need a new plan, not silent regeneration under old approval.
        for name,digest in data['sources'].items():
            if adapters.sha(native.source(root,name).encode())!=digest:raise ValueError('Canonical source changed; prepare and approve a new plan')
        if journal and journal['phase']=='rolling_back':raise ValueError('Complete interrupted rollback before reapply')
    elif not journal:return dict(action=action,files_changed=0,phase='not applied')
    desired='after' if action=='apply' else 'before'
    for row in data['entries']:
        now=snapshot(Path(row['target']))
        if journal is None and now!=row['before'] or journal and now not in (row['before'],row['after']):raise ValueError('External target changes; no overwrite')
    changes=sum(snapshot(Path(r['target']))!=r[desired] for r in data['entries'])
    if dry:return dict(action=action,dry_run=True,files_to_change=changes,plan_id=ident,permission_changes=0)
    # Prevent overlapping rollout transactions from breaking predecessor rollback.
    for other in (root/STORAGE).glob('*/journal.json'):
        if other.parent==folder:continue
        state=json.loads(other.read_text())
        if state.get('phase')!='rolled_back':raise ValueError('Another native rollout transaction is active; rollback it first')
    if journal is None:
        for index,row in enumerate(data['entries']):
            if row['before']['kind']=='file':
                raw=Path(row['target']).read_bytes()
                if adapters.sha(raw)!=row['before']['sha256']:raise ValueError('Source changed before backup')
                backup=folder/(str(index)+'.before')
                if backup.exists() and backup.read_bytes()!=raw:raise ValueError('Existing backup conflict')
                if not backup.exists():adapters.atomic(backup,raw)
        journal=dict(plan_id=ident,phase='prepared',approval=dict(exact_plan_id=approve),created_directories=[])
        adapters.save(folder/'journal.json',journal) # Persist approval and backups before writes.
    if action=='rollback':
        journal['phase']='rolling_back';adapters.save(folder/'journal.json',journal)
    order=list(enumerate(data['entries']))
    if action=='rollback':order.reverse()
    for index,row in order:
        path=Path(row['target']);now=snapshot(path);target=row[desired]
        no_link_parents(path,home);check_aliases(data)
        if now not in (row['before'],row['after']):raise ValueError('Concurrent target edit; recovery journal retained')
        if now==target:continue
        missing=[];parent=path.parent
        while not parent.exists():missing.append(parent);parent=parent.parent
        for directory in reversed(missing):
            # Record before creation so interrupted application remains reversible.
            if str(directory) not in journal['created_directories']:
                journal['created_directories'].append(str(directory));adapters.save(folder/'journal.json',journal)
            directory.mkdir(mode=0o700)
        if target['kind']=='absent':path.unlink()
        elif target['kind']=='symlink':
            temporary=path.parent/('.ai-env-link-'+ident[:12])
            if temporary.exists() or temporary.is_symlink():raise ValueError('Unexpected temporary alias; review required')
            temporary.symlink_to(target['link'],target_is_directory=True);os.replace(temporary,path)
        else:
            raw=(folder/(target['sha256']+'.payload')).read_bytes() if desired=='after' else (folder/(str(index)+'.before')).read_bytes()
            if adapters.sha(raw)!=target['sha256']:raise ValueError('Pre-write payload/backup hash failure')
            adapters.atomic(path,raw,target['mode'])
        if snapshot(path)!=target:raise ValueError('Target readback mismatch')
    if action=='rollback':
        for name in reversed(journal['created_directories']):
            directory=Path(name);no_link_parents(directory,home)
            if directory.is_symlink():raise ValueError('Created directory replaced by symlink')
            try:directory.rmdir()
            except OSError:pass # Retain owner-added contents.
    journal['phase']='active' if action=='apply' else 'rolled_back';adapters.save(folder/'journal.json',journal)
    return dict(action=action,plan_id=ident,files_changed=changes,phase=journal['phase'],permission_changes=0)


def inspect(root,ident):
    data,folder=load(root,ident);check_aliases(data);journal=journal_integrity(data,folder)
    rows=[dict(target=r['target'],role=r['role'],before_matches=snapshot(Path(r['target']))==r['before'],after_matches=snapshot(Path(r['target']))==r['after']) for r in data['entries']]
    current=True
    for name,digest in data['sources'].items():
        try:current=current and adapters.sha(native.source(root,name).encode())==digest
        except (OSError,ValueError):current=False
    return dict(plan_id=ident,phase=journal['phase'] if journal else 'staged',entries=rows,canonical_sources_current=current,implementation_current=data.get('implementation')==implementation_hashes(),permission_changes=[],MCP_changes=[],runtime='unverified')


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['plan','apply','rollback','verify'])
    parser.add_argument('--profiles',nargs='+');parser.add_argument('--plan');parser.add_argument('--approve');parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    if args.action!='plan' and not args.plan:parser.error('--plan is required')
    if args.profiles and args.action!='plan':parser.error('--profiles is for plan only')
    if args.dry_run and args.action not in ('apply','rollback'):parser.error('--dry-run is for mutations only')
    if args.action=='plan':
        data=stage(ROOT,Path.home(),args.profiles)
        print(json.dumps(dict(plan_id=data['id'],entries=len(data['entries']),selected_profiles=[p['id'] for p in data['profiles']],permission_changes=[],MCP_changes=[],activation='not applied'),indent=2));return
    lock=contextlib.nullcontext()
    if args.action in ('apply','rollback') and not args.dry_run:
        (ROOT/'adapters/private').mkdir(parents=True,exist_ok=True,mode=0o700);lock=(ROOT/'adapters/private/apply.lock').open('a')
    with lock as handle:
        if handle is not None:fcntl.flock(handle.fileno(),fcntl.LOCK_EX)
        result=inspect(ROOT,args.plan) if args.action=='verify' else mutate(ROOT,args.plan,args.action,args.dry_run,args.approve)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
