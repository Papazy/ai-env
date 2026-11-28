"""Build only allowlisted public context into native instruction/skill payloads."""
import json
import re
from pathlib import Path
import adapters

BEGIN=b'<!-- BEGIN AI-ENV NATIVE V1 -->'
END=b'<!-- END AI-ENV NATIVE V1 -->'
SKILLS={
 'ai-env-context':('Discover scoped repository context for the current task.', ['workflows/context-discovery.md']),
 'ai-env-pr':('Prepare a PR draft from the real diff and the owner\'s writing standards.', ['workflows/pr-preparation.md','standards/pr-writing.md','standards/writing.md']),
 'ai-env-verify':('Verify acceptance criteria and report executed, passed, failed and unknown checks.', ['workflows/verification.md']),
 'ai-env-handoff':('Prepare a task handoff preserving exact acceptance criteria and failed approaches.', ['workflows/handoff.md']),
 'ai-env-preference':('Record a scoped preference proposal for explicit owner approval.', ['workflows/preference-proposals.md']),
 'ai-env-writing':('Write or edit substantial content using confirmed audience and language preferences.', ['standards/writing.md']),
 'ai-env-ui':('Design or review a product-specific UI using confirmed visual priorities.', ['standards/ui-design.md'])}
REWRITES={
 'workflows/context-discovery.md':{
  '3. Read personal/confirmed.md and this workflow index only as needed. The helper python3 ~/ai-env/bin/context.py --project <workspace> lists canonical context explicitly registered for the matching workspace. It prints paths, without opening all documents.':'3. The native global instructions already contain the confirmed personal defaults. Discover project context only within the current authorized repository or from an explicitly selected owner-provided file. Do not open a global registry or unrelated context store automatically.',
  'The project registry starts empty. There is no automatic repository scanning or employer knowledge import. Use of this helper does not grant additional filesystem or tool permissions.':'No automatic employer knowledge import or task archive traversal is authorized.'},
 'workflows/pr-preparation.md':{
  'Read standards/pr-writing.md and the relevant writing guidance. Confirmed preferences supply the concise defaults; load detailed style guidance only for this task.':'The PR and writing standards are embedded below; no external standard-file read is needed.',
  'Inspect the actual working-tree and branch diff. The helper python3 ~/ai-env/bin/pr-context.py --repo <workspace> --base <verified-ref> gathers local Git metadata, diff statistics, the branch diff and uncommitted changes using read-only Git commands. Untracked files are listed but their contents are not included. Read relevant untracked files locally if the proposed change requires them. Keep confidential diff output local.':'Inspect the actual repository with native read tools and Git: confirm pwd and git rev-parse --show-toplevel; inspect git status, verified base/head refs, branch and working-tree diffs, and relevant untracked files. Use --no-ext-diff and --no-textconv for diff inspection. Read the applicable repository instructions and PR template. Keep confidential diff output local.'},
 'workflows/handoff.md':{
  'Create a local task record from tasks/handoff-template.json. Fill objective, constraints, current state, workspace, relevant evidence, failed approaches, acceptance criteria and verification records. Preserve exact acceptance criteria across the handoff.':'Create an explicitly selected local task record using the embedded JSON shape below. Fill objective, constraints, current state, workspace, relevant evidence, failed approaches, acceptance criteria and verification records. Preserve exact acceptance criteria across the handoff.',
  'Before handing off, check completeness with python3 ~/ai-env/bin/context.py --validate-handoff <file>. This validates the record\'s shape and required evidence fields. The receiving agent still needs to read and assess it.':'Check that required strings are nonempty, list fields are lists, acceptance criteria preserve the original text, and checks distinguish execution from result. A skipped/unknown execution has unknown result; skipped checks need a reason. The receiving agent still needs to assess the evidence.'},
 'workflows/preference-proposals.md':{
  'Treat a correction as scoped to its task unless the owner explicitly generalizes it. Record a proposal in personal/proposal-template.json with the candidate rule, scope, source reference, confidence, conflict/supersession notes and status pending.':'Treat a correction as scoped to its task unless the owner explicitly generalizes it. Use the embedded proposal shape below in an owner-selected local record; never edit native generated defaults to approve a proposal.'}}


def source(root,name):
    allowed={'personal/confirmed.md','personal/approvals.json','tasks/handoff-template.json','personal/proposal-template.json'}
    allowed.update(x for _,names in SKILLS.values() for x in names)
    if name not in allowed:raise ValueError('Context source is not allowlisted')
    path=root/name
    if path.is_symlink() or path.resolve()!=path.absolute():raise ValueError('Canonical source symlinks require review')
    text=path.read_text()
    if len(text.encode())>20000:raise ValueError('Canonical context unexpectedly large')
    if re.search(r'/Users/|/private/var/folders/|-----BEGIN .*PRIVATE KEY|(?:sk-proj-|ghp_)[A-Za-z0-9_-]{20,}',text):raise ValueError('Private pattern in canonical context')
    return text


def generate(root):
    sources={}
    def get(name):
        text=source(root,name);sources[name]=adapters.sha(text.encode());return text
    confirmed=get('personal/confirmed.md')
    approval=json.loads(get('personal/approvals.json'))
    if {x['id'] for x in approval['confirmed'] if x['status']=='owner_confirmed'}!={f'PREF-{i:02d}' for i in range(1,7)}:
        raise ValueError('Six confirmed owner preferences required')
    # Preserve every preference/goals bullet; omit only the long provenance intro.
    summary='\n'.join(line for line in confirmed.splitlines() if line.startswith('- '))
    summary=re.sub(r'Follow the owner-selected reference style in standards/pr-writing.md;', 'Use the reference-informed PR skill;',summary)
    summary=summary.replace('Details: standards/writing.md.','Details are in the native writing skill.')
    summary=summary.replace('standards/ui-design.md separates confirmed priorities from proposed guidance.','The native UI skill separates confirmed priorities from proposed guidance.')
    summary=re.sub(r'\s*See personal/approvals.json[^\n]*','',summary)
    index='\n'.join('- '+name+': '+desc for name,(desc,_) in SKILLS.items())
    body=('Generated from the owner-approved ai-env canonical sources; do not edit this block directly.\n'
          'These are personal defaults. The current request, applicable repository constraints and host security policy retain their scope. Resolve material conflicts explicitly.\n\n'
          +summary+'\n\nLoad the relevant native skill on demand; no read of the ai-env directory is required for these defaults or skill bodies. The context library is not the task repository.\n'
          +index+'\n\nPrivate memories, project registries, research evidence and recovery files are not part of this context. Never load them automatically. Select project/task information explicitly. Native tool permissions still apply; stop and report denial instead of bypassing it.\n')
    global_block=b'\n\n'+BEGIN+b'\n'+body.encode()+END+b'\n'
    skills={}
    for name,(description,names) in SKILLS.items():
        parts=[]
        for filename in names:
            text=get(filename)
            for old,new in REWRITES.get(filename,{}).items():
                if old not in text:raise ValueError('Canonical workflow changed; review native transformation')
                text=text.replace(old,new)
            parts.append(text.strip())
        if name=='ai-env-handoff':parts.append('Task record shape:\n\n```json\n'+get('tasks/handoff-template.json').strip()+'\n```')
        if name=='ai-env-preference':parts.append('Pending proposal shape:\n\n```json\n'+get('personal/proposal-template.json').strip()+'\n```')
        text='---\nname: '+name+'\ndescription: '+description+'\n---\n\nGenerated from canonical ai-env sources. Detailed standards retain their confirmed/proposed status. Native permissions are unchanged.\n\n'+'\n\n'.join(parts)+'\n'
        if re.search(r'~/ai-env|standards/[^\s]+\.md|personal/[^\s]+\.json|tasks/handoff-template',text):raise ValueError('Generated skill still depends on external canonical files')
        skills[name]=text.encode()
    return dict(global_block=global_block,skills=skills,sources=sources)


def replace_block(before,native):
    data=before
    for begin,end in [(adapters.BEGIN,adapters.END),(BEGIN,END)]:
        if data.count(begin)!=data.count(end) or data.count(begin)>1:raise ValueError('Ambiguous instruction markers')
        if begin in data:
            start=data.index(begin);finish=data.index(end)+len(end)
            # Legacy append blocks own two leading and one trailing newline.
            if data[max(0,start-2):start]==b'\n\n':start-=2
            if data[finish:finish+1]==b'\n':finish+=1
            data=data[:start]+data[finish:]
    return data+native
