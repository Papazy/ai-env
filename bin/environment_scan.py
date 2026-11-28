"""Bounded, local metadata inspection. No agent, wrapper, MCP or hook execution."""
import hashlib
import json
import os
import re
import shutil
import tomllib
from collections import Counter
from pathlib import Path

CONFIG_NAMES = ('settings.json', 'settings.local.json', '.mcp.json', 'config.toml',
                'hooks.json', 'opencode.json', 'opencode.jsonc', 'mcp_config.json')
INSTRUCTIONS = ('AGENTS.md', 'AGENTS.override.md', 'CLAUDE.md', 'GEMINI.md')
BEGIN = b'<!-- BEGIN AI-ENV FOUNDATION V1 -->'
END = b'<!-- END AI-ENV FOUNDATION V1 -->'


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(value).hexdigest()


def opaque(path):
    return 'E-' + digest(str(path))[:16]


def jsonc(text):
    # Preserve strings, including URLs, escaped quotes and comma/bracket text.
    out, i = [], 0
    while i < len(text):
        if text[i] == '"':
            start = i
            i += 1
            while i < len(text):
                if text[i] == '\\':
                    i += 2
                elif text[i] == '"':
                    i += 1
                    break
                else:
                    i += 1
            out.append(text[start:i])
        elif text[i:i+2] == '//':
            end = text.find('\n', i)
            i = len(text) if end < 0 else end
        elif text[i:i+2] == '/*':
            end = text.find('*/', i+2)
            if end < 0:
                raise ValueError('Unclosed JSON comment')
            out.append(' ')
            i = end + 2
        elif text[i] == ',':
            # Comments have already been stripped by a separate pass below.
            out.append(',')
            i += 1
        else:
            out.append(text[i])
            i += 1
    text, out, i = ''.join(out), [], 0
    while i < len(text):
        if text[i] == '"':
            start = i
            i += 1
            while i < len(text):
                if text[i] == '\\':
                    i += 2
                elif text[i] == '"':
                    i += 1
                    break
                else:
                    i += 1
            out.append(text[start:i])
        else:
            tail = text[i+1:].lstrip() if text[i] == ',' else ''
            if not (text[i] == ',' and tail[:1] in (']', '}')):
                out.append(text[i])
            i += 1
    return json.loads(''.join(out))


def file_meta(path, references):
    ident = opaque(path)
    references[ident] = str(path)
    try:
        if path.resolve().name not in (*CONFIG_NAMES, *INSTRUCTIONS, 'SKILL.md'):
            return dict(evidence=ident, error='unexpected symbolic link destination filename')
        stat = path.stat()
        if not path.is_file():
            return dict(evidence=ident, error='not a regular file')
        if stat.st_size > 2_000_000:
            return dict(evidence=ident, error='metadata read size limit')
        data = path.read_bytes()
        return dict(evidence=ident, sha256=digest(data), bytes=len(data),
                    physical_id=digest([stat.st_dev, stat.st_ino])[:16],
                    symlink=path.is_symlink())
    except OSError as error:
        return dict(evidence=ident, error=type(error).__name__)


def config(path, references):
    meta = file_meta(path, references)
    if 'error' in meta:
        return meta
    try:
        text = path.read_text()
        data = tomllib.loads(text) if path.suffix == '.toml' else jsonc(text)
        if not isinstance(data, dict):
            raise ValueError('Non-object configuration')
    except (ValueError, OSError, UnicodeError) as error:
        return dict(**meta, parse='failed', error=type(error).__name__)
    # Never return raw commands, URLs, environment values, permission patterns,
    # provider settings or model/account fields. Fingerprints stay local.
    mcps = data.get('mcp_servers', data.get('mcpServers', data.get('mcp', {})))
    servers = []
    if isinstance(mcps, dict):
        for name, item in mcps.items():
            if not isinstance(item, dict):
                continue
            command = item.get('command')
            if isinstance(command, list):
                command = command[0] if command else None
            executable = Path(command).name if isinstance(command, str) else None
            transport = item.get('type')
            if transport not in ('local', 'remote', 'stdio', 'http', 'sse'):
                transport = 'stdio' if command else 'URL' if item.get('url') else 'unknown'
            servers.append(dict(id='M-'+digest(name)[:16],
                                label=name if name in ('context7', 'filesystem', 'memory', 'git', 'fetch', 'playwright') else 'opaque server',
                                configured_enabled=item.get('enabled', not item.get('disabled', False)) is True,
                                transport=transport,
                                executable=executable if executable in ('node', 'npx', 'uv', 'uvx', 'python', 'python3', 'docker', 'git') else 'custom or absent',
                                definition_state='profile-local; arguments and environment omitted',
                                runtime='unverified'))
    hooks = data.get('hooks', {})
    hook_events, handlers = [], 0
    if isinstance(hooks, dict):
        for event, rules in hooks.items():
            if event == 'state':  # Codex metadata state is not a hook handler.
                continue
            for rule in rules if isinstance(rules, list) else [rules]:
                if not isinstance(rule, dict):
                    continue
                entries = rule.get('hooks', [rule])
                if not isinstance(entries, list):
                    entries = [entries]
                count = sum(isinstance(h, dict) and any(k in h for k in ('command', 'prompt', 'url', 'type')) for h in entries)
                if count:
                    hook_events.append(event if re.fullmatch(r'[A-Za-z]{1,40}', event) else 'opaque event')
                    handlers += count
    plugins = data.get('enabledPlugins', {})
    permission = data.get('permissions', data.get('permission', {}))
    effects = Counter()
    def walk(item):
        if isinstance(item, dict):
            for key, value in item.items():
                if key in ('allow', 'deny', 'ask') and isinstance(value, list):
                    effects[key] += len(value)
                else:
                    walk(value)
        elif isinstance(item, list):
            for value in item:
                walk(value)
        elif isinstance(item, str) and item in ('allow', 'deny', 'ask'):
            effects[item] += 1
    walk(permission)
    policy = dict(permissions=permission, **{k:data[k] for k in ('approval_policy', 'sandbox_mode', 'skipDangerousModePermissionPrompt') if k in data})
    context = {k:data[k] for k in ('project_doc_max_bytes', 'tool_output_token_limit', 'model_context_window', 'model_auto_compact_token_limit', 'compaction') if k in data}
    # Values for context controls are hashed, not exported: some variants may
    # contain nested fields beyond the known installed schema.
    return dict(**meta, parse='parsed', mcp=sorted(servers, key=lambda x:x['id']),
                hooks=dict(events=sorted(set(hook_events)), handlers=handlers,
                           fingerprint=digest(hooks)),
                plugins=dict(enabled=sum(v is True for v in plugins.values()) if isinstance(plugins, dict) else 0,
                             disabled=sum(v is False for v in plugins.values()) if isinstance(plugins, dict) else 0,
                             package_entries=len(data.get('plugin', [])) if isinstance(data.get('plugin'), list) else 0,
                             fingerprint=digest([plugins, data.get('plugin', [])])),
                policy=dict(effects=dict(effects), fingerprint=digest(policy),
                            configured=bool(permission) or any(k in data for k in ('approval_policy','sandbox_mode','skipDangerousModePermissionPrompt'))),
                context=dict(control_count=len(context), fingerprint=digest(context),
                             instruction_patterns=len(data['instructions']) if isinstance(data.get('instructions'), list) else None))


def skill_tree(root, references):
    rows, visited, errors = [], set(), []
    if not root.is_dir():
        return rows, errors
    for parent, dirs, files in os.walk(root, followlinks=True):
        try:
            stat = Path(parent).stat()
            key = (stat.st_dev, stat.st_ino)
            if key in visited:
                dirs[:] = []
                continue
            visited.add(key)
        except OSError:
            dirs[:] = []
            errors.append('skill directory unavailable')
            continue
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', '.trash') and len(Path(parent).relative_to(root).parts) < 5]
        if len(visited) > 4000:
            errors.append('skill directory traversal limit')
            break
        if 'SKILL.md' in files:
            path = Path(parent)/'SKILL.md'
            meta = file_meta(path, references)
            rows.append(dict(id='S-'+digest(path.parent.name)[:16], **meta))
    return rows, errors


def discover(home, environ):
    roots = []
    if home.is_dir():
        for path in sorted(home.iterdir()):
            match = re.fullmatch(r'\.(claude|codex)(?:[-_](?:acc[-_]|profile[-_])?\d+)?', path.name)
            if match and path.is_dir():
                roots.append((match[1], path.name.lstrip('.'), path))
    orca = home/'Library/Application Support/orca'
    for index, path in enumerate(sorted(orca.glob('codex-accounts/*/home'))):
        roots.append(('codex', 'orca-slot-'+str(index+1), path))
    if (orca/'codex-runtime-home/home').is_dir():
        roots.append(('codex', 'orca-runtime', orca/'codex-runtime-home/home'))
    roots += [('opencode', 'opencode', home/'.config/opencode'),
              ('antigravity', 'antigravity', home/'.gemini/config')]
    for variable, app, suffix in [('CLAUDE_CONFIG_DIR', 'claude', ''), ('CODEX_HOME', 'codex', ''),
                                   ('OPENCODE_CONFIG_DIR', 'opencode', ''),
                                   ('XDG_CONFIG_HOME', 'opencode', 'opencode')]:
        if environ.get(variable):
            path = Path(environ[variable]).expanduser()
            if not path.is_absolute():
                continue
            path /= suffix
            if all(path.absolute() != p.absolute() for _, _, p in roots):
                roots.append((app, 'override-'+variable.lower(), path))
    return roots


def scan(home, manifest, environ=None):
    environ = os.environ if environ is None else environ
    references, rows, issues = {}, [], []
    for app, label, root in discover(home, environ):
        ref = opaque(root)
        references[ref] = str(root)
        row = dict(id=label, agent=app, evidence=ref, present=root.is_dir(),
                   instructions=[], configurations=[], skills=[], skill_scan_errors=[],
                   runtime='unverified', cli_environment='host PATH only; per-launch overrides unverified')
        for name in INSTRUCTIONS:
            path = root/name
            if path.exists() or path.is_symlink():
                meta = file_meta(path, references)
                if 'error' not in meta:
                    content = path.read_bytes()
                    meta.update(filename=name, managed_blocks=content.count(BEGIN),
                                managed_complete=content.count(BEGIN)==content.count(END)==1)
                row['instructions'].append(meta)
        for name in CONFIG_NAMES:
            path = root/name
            if path.exists():
                row['configurations'].append(config(path, references))
        row['skills'], row['skill_scan_errors'] = skill_tree(root/'skills', references)
        for folder in ('commands', 'agents', 'rules', 'hooks', 'plugins'):
            path = root/folder
            # Presence only: do not traverse plugin caches, scripts or auth data.
            row[folder+'_directory_present'] = path.is_dir()
        rows.append(row)
    shared, shared_errors = skill_tree(home/'.agents/skills', references)
    tools = []
    for tool in manifest['cli_tools']:
        executable = shutil.which(tool['command'], path=environ.get('PATH', ''))
        evidence = opaque(executable) if executable else None
        if executable:
            references[evidence] = executable
        tools.append(dict(id=tool['id'], command=tool['command'], status=tool['status'],
                          found=executable is not None, evidence=evidence,
                          runtime='not executed by parity inspection'))
    groups = {}
    for row in rows:
        for item in row['instructions']:
            if item.get('physical_id'):
                groups.setdefault(item['physical_id'], []).append(row['id'])
    return dict(profiles=rows, shared_skills=shared, shared_skill_errors=shared_errors,
                instruction_alias_groups=[dict(id='G-'+key, profiles=sorted(set(value))) for key,value in groups.items() if len(set(value))>1],
                tools=tools, references=references, issues=issues,
                discovery_limits=['Numbered homes, current directory overrides and retained Orca namespaces; dormant shell-only overrides use the prior inventory, not execution.',
                                  'No credential files, transcripts, account databases or external endpoints opened.',
                                  'Profile skill directories and shared skill tree inspected; plugin caches are presence-only and not proof of enabled skills.',
                                  'Host PATH does not prove a launcher or app has the same PATH.',
                                  'Other instruction imports and precedence remain agent-runtime dependent.'])
