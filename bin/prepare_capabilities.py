#!/usr/bin/env python3
"""Stage native skill files and MCP snippets only. Never writes agent profiles."""
import json
import re
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import adapters
import native_context

ROOT=Path(__file__).resolve().parents[1]


def render_mcp(definition):
    # Deliberately one reviewed public endpoint; this is not a generic secret or
    # provider configuration copier. Native connection/auth remain owner actions.
    if definition['id']!='context7' or definition['transport']!='http' or definition['url']!='https://mcp.context7.com/mcp':
        raise ValueError('Only the staged public Context7 definition is supported')
    url=definition['url']
    return {
        'claude.mcp.json':(json.dumps({'mcpServers':{'context7':{'type':'http','url':url}}},indent=2)+'\n').encode(),
        'codex.mcp.toml':('[mcp_servers.context7]\nurl = '+json.dumps(url)+'\nenabled = false\n').encode(),
        'opencode.mcp.json':(json.dumps({'mcp':{'context7':{'type':'remote','url':url,'enabled':False}}},indent=2)+'\n').encode()
    }


def prepare(root):
    output=root/'adapters/private/capability-proposal'
    output.mkdir(parents=True,exist_ok=True,mode=0o700)
    files={}
    generated=native_context.generate(root)
    for name,data in generated['skills'].items():
        if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',name):raise ValueError('Invalid native skill name')
        if not data.startswith(('---\nname: '+name+'\n').encode()):raise ValueError('Skill name and directory mismatch')
        files['skills/'+name+'/SKILL.md']=data
    definition=json.loads((root/'adapters/templates/mcp/context7.json').read_text())
    for name,data in render_mcp(definition).items():files['mcp/'+name]=data
    changed=0
    for name,data in files.items():
        path=output/name;path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        if not path.exists() or path.read_bytes()!=data:
            adapters.atomic(path,data);changed+=1
    plan=dict(approval_status='pending',profile_writes=0,
              staged_files={name:adapters.sha(data) for name,data in files.items()},
              deployment='No automatic deployment. Select capabilities and native targets after owner approval; preserve existing entries and permissions.',
              canonical_sources=generated['sources'],
              skill_targets=dict(claude='selected native skill-directory aliases to the shared physical skill set; exact-plan approval required',
                                 codex='HOME/.agents/skills; one shared physical set, not per-account copies',
                                 opencode='compatible HOME/.agents/skills discovery; no second OpenCode installation'),
              mcp_notes='Codex/OpenCode snippets explicitly disabled. Claude snippet is inert in staging only; do not copy into an active .mcp.json before native scope/auth approval.')
    target=output/'plan.json';data=(json.dumps(plan,indent=2)+'\n').encode()
    if not target.exists() or target.read_bytes()!=data:adapters.atomic(target,data)
    return dict(profile_writes=0,files_changed=changed,staged_files=len(files),approval_status='pending')


if __name__=='__main__':
    import os
    os.umask(0o077)
    print(json.dumps(prepare(ROOT),indent=2))
