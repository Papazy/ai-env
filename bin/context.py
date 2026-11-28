#!/usr/bin/env python3
"""Locate explicitly scoped context. No model calls and no automatic content injection."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def project_context(root,workspace):
    workspace=Path(workspace).resolve()
    matches=[]
    registry=root/'projects/registry.json'
    entries=json.loads(registry.read_text()) if registry.is_file() else []
    if not isinstance(entries,list):raise ValueError('Project registry must be a list')
    seen=set()
    for entry in entries:
        if not isinstance(entry,dict) or not isinstance(entry.get('workspace'),str) or not entry['workspace'].strip():raise ValueError('Project workspace must be a nonempty absolute path')
        target=Path(entry['workspace']).expanduser()
        if not target.is_absolute():raise ValueError('Project workspace must be absolute')
        target=target.resolve()
        if target in seen:raise ValueError('Duplicate workspace mappings require review')
        seen.add(target)
        if not isinstance(entry.get('context'),list) or not all(isinstance(x,str) and x.strip() for x in entry['context']):raise ValueError('Project context must be a list of nonempty paths')
        if workspace==target or workspace.is_relative_to(target):
            matches.append((len(target.parts),entry))
    if not matches:return []
    entry=max(matches,key=lambda x:x[0])[1]
    paths=[]
    for name in entry.get('context',[]):
        p=(root/'projects'/name).resolve()
        if not p.is_relative_to((root/'projects').resolve()):raise ValueError('Project context escapes the projects directory')
        if not p.is_file():raise ValueError('Registered project context is missing')
        paths.append(str(p))
    return paths
def validate_handoff(row):
    for field in ('objective','workspace','current_state'):
        if not isinstance(row.get(field),str) or not row[field].strip():raise ValueError('Missing '+field)
    for field in ('constraints','evidence','failed_approaches','acceptance_criteria','verification','remaining_work','authorization_boundaries'):
        if not isinstance(row.get(field),list):raise ValueError('Missing list '+field)
    if not row['acceptance_criteria'] or not all(isinstance(x,str) and x.strip() for x in row['acceptance_criteria']):raise ValueError('Nonempty acceptance criteria are required')
    if row.get('sensitivity') not in ('restricted','personal','shareable'):raise ValueError('Unknown sensitivity')
    for check in row['verification']:
        if not isinstance(check,dict):raise ValueError('Verification check must be an object')
        if check.get('execution') not in ('executed','skipped','unknown') or check.get('result') not in ('passed','failed','unknown'):raise ValueError('Invalid verification state')
        if check['execution']!='executed' and check['result']!='unknown':raise ValueError('Unexecuted check cannot have a pass/fail result')
        if check['execution']=='skipped' and not check.get('reason'):raise ValueError('Skipped check needs a reason')
    return True
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--project');parser.add_argument('--validate-handoff',type=Path);args=parser.parse_args()
    if args.validate_handoff:
        validate_handoff(json.loads(args.validate_handoff.read_text()));print('Handoff structure valid');return
    paths=[str(ROOT/'AGENTS.md'),str(ROOT/'personal/confirmed.md'),str(ROOT/'standards/README.md')]
    if args.project:paths+=project_context(ROOT,args.project)
    print(json.dumps(dict(context_paths=paths,workflows=[p.name for p in sorted((ROOT/'workflows').glob('*.md'))]),indent=2))
if __name__=='__main__':main()
