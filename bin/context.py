#!/usr/bin/env python3
"""Locate explicitly scoped context. No model calls and no automatic content injection."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def project_context(root,workspace):
    workspace=Path(workspace).resolve()
    matches=[]
    registry=root/'projects/registry.json'
    for entry in json.loads(registry.read_text()) if registry.is_file() else []:
        target=Path(entry['workspace']).expanduser().resolve()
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
    if not row['acceptance_criteria']:raise ValueError('Acceptance criteria are required')
    if row.get('sensitivity') not in ('restricted','personal','shareable'):raise ValueError('Unknown sensitivity')
    for check in row['verification']:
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
