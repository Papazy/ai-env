#!/usr/bin/env python3
"""Gather real local Git evidence without running repository scripts or publishing."""
import argparse,subprocess,json,os
from pathlib import Path
def git(repo,*args):
    env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
    p=subprocess.run(['git','-c','core.fsmonitor=false','--no-pager','-C',str(repo),*args],capture_output=True,text=True,check=True,env=env)
    return p.stdout
def gather(repo,base):
    root=Path(git(repo,'rev-parse','--show-toplevel').strip())
    commit=git(root,'rev-parse','--verify','--end-of-options',base+'^{commit}').strip()
    conventions=[]
    for name in ('AGENTS.md','AGENTS.override.md','CLAUDE.md','CONTRIBUTING.md','.github/pull_request_template.md','.github/PULL_REQUEST_TEMPLATE.md','docs/CONTRIBUTING.md'):
        if (root/name).is_file():conventions.append(str(root/name))
    folder=root/'.github/PULL_REQUEST_TEMPLATE'
    if folder.is_dir():conventions += [str(p) for p in sorted(folder.glob('*.md'))]
    changed=git(root,'diff','--no-ext-diff','--no-textconv','--name-only','-z',commit+'...HEAD').split(chr(0))
    changed+=git(root,'diff','--no-ext-diff','--no-textconv','--name-only','-z','HEAD').split(chr(0))
    changed+=git(root,'ls-files','--others','--exclude-standard','-z').split(chr(0))
    for name in changed:
        if not name:continue
        parent=(root/name).parent
        while parent!=root and parent.is_relative_to(root):
            for filename in ('AGENTS.md','AGENTS.override.md','CLAUDE.md'):
                if (parent/filename).is_file():conventions.append(str(parent/filename))
            parent=parent.parent
    conventions=list({(Path(p).stat().st_dev,Path(p).stat().st_ino):p for p in reversed(conventions)}.values())
    conventions.reverse()
    return dict(repository=str(root),base_commit=commit,head=git(root,'rev-parse','HEAD').strip(),conventions_to_read=conventions,status=git(root,'status','--porcelain=v1'),branch_stat=git(root,'diff','--no-ext-diff','--no-textconv','--stat',commit+'...HEAD'),branch_diff=git(root,'diff','--no-ext-diff','--no-textconv',commit+'...HEAD'),working_diff=git(root,'diff','--no-ext-diff','--no-textconv','HEAD'),untracked=git(root,'ls-files','--others','--exclude-standard'))
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--base',required=True);a=p.parse_args()
    print(json.dumps(gather(a.repo,a.base),indent=2))
if __name__=='__main__':main()
