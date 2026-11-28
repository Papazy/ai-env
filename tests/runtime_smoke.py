#!/usr/bin/env python3
"""Opt-in synthetic smoke: one launch per pilot, no launch retries, private logs.

Preparation is free. --run requires a local approval record and consumes quota.
This is an acceptance-test driver, not an agent framework or account manager.
"""
import argparse
import fcntl
import hashlib
import json
import os
import re
import stat
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT/'adapters/private/activation'
PROFILES = {'claude':'claude', 'codex':'codex-acc-2', 'opencode':'opencode'}
sys.path.insert(0,str(ROOT/'bin'))
import adapters

# Literal metadata from the owner's inspected claude1 function. No credential
# values are read/copied; child-process routing matches that selected launcher.
CLAUDE1_UNSET=('ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','ANTHROPIC_MODEL',
              'ANTHROPIC_DEFAULT_FABLE_MODEL','ANTHROPIC_DEFAULT_OPUS_MODEL','ANTHROPIC_DEFAULT_SONNET_MODEL',
              'ANTHROPIC_DEFAULT_HAIKU_MODEL','ANTHROPIC_DEFAULT_MODEL','CLAUDE_CODE_SUBAGENT_MODEL',
              'CLAUDE_CODE_USE_BEDROCK','CLAUDE_CODE_USE_VERTEX','CLAUDE_CODE_USE_FOUNDRY')


def approved_profiles(approval):
    profiles=approval.get('profiles',{'claude':'claude','codex':'codex-acc-2','opencode':'opencode'})
    allowed={'claude':{'claude','claude-acc-1'},'codex':{'codex-acc-2'},'opencode':{'opencode'}}
    if not isinstance(profiles,dict) or not profiles or any(k not in allowed or v not in allowed[k] for k,v in profiles.items()):
        raise ValueError('Unapproved profile mapping')
    if not approval.get('owner_approved') or approval.get('max_invocations')!=len(profiles) or approval.get('max_seconds_per_invocation')!=180:
        raise ValueError('Explicit owner launch/profile/deadline approval required')
    return profiles


def temporary_adapter(home,private):
    target=home/'.claude-acc-1/CLAUDE.md'
    if target.resolve()!=target.absolute() or target.is_symlink() or not target.parent.is_dir():
        raise ValueError('Unexpected claude1 instruction target')
    exists=target.exists()
    if exists and (not target.is_file() or target.stat().st_nlink!=1):raise ValueError('Unexpected instruction file type')
    before=target.read_bytes() if exists else b''
    if adapters.BEGIN in before:raise ValueError('Existing managed adapter requires review before temporary activation')
    mode=stat.S_IMODE(target.stat().st_mode) if exists else 0o600
    after=before+adapters.block('claude',ROOT)
    backup=private/'claude1-instruction.before'
    if exists:backup.write_bytes(before)
    record=dict(target=str(target),existed=exists,before=adapters.sha(before),after=adapters.sha(after),mode=mode,backup=str(backup))
    save(private/'temporary-adapter.json',record)
    adapters.atomic(target,after,mode)
    return record


def restore_adapter(record):
    target=Path(record['target'])
    if target.is_symlink() or target.resolve()!=target.absolute() or not target.is_file() or target.stat().st_nlink!=1:
        raise ValueError('Temporary adapter target changed; automatic restoration refused')
    if adapters.sha(target.read_bytes())!=record['after'] or stat.S_IMODE(target.stat().st_mode)!=record['mode']:
        raise ValueError('Owner changes detected; automatic restoration refused')
    if record['existed']:
        before=Path(record['backup']).read_bytes()
        if adapters.sha(before)!=record['before']:raise ValueError('Temporary adapter backup changed')
        adapters.atomic(target,before,record['mode'])
    else:target.unlink()
    return True


def launch_configuration(agent,profile,repo,prompt):
    executable=shutil.which(agent)
    if not executable:raise ValueError('Pilot executable unavailable')
    env=os.environ.copy()
    # subprocess cwd alone does not update inherited PWD. Pin both the process
    # environment and OpenCode's documented native directory selector.
    env['PWD']=str(repo)
    if agent=='claude':
        env['CLAUDE_CONFIG_DIR']=str(Path.home()/('.claude-acc-1' if profile=='claude-acc-1' else '.claude'))
        if profile=='claude-acc-1':
            for key in CLAUDE1_UNSET:env.pop(key,None)
        env['CLAUDE_CODE_MAX_OUTPUT_TOKENS']='1500';env['CLAUDE_CODE_MAX_RETRIES']='0'
        command=[executable,'-p','--verbose','--output-format','stream-json','--no-session-persistence',prompt]
    elif agent=='codex':
        env['CODEX_HOME']=str(Path.home()/'.codex-acc-2')
        command=[executable,'exec','--json','--ephemeral',prompt]
    else:
        env['OPENCODE_CONFIG_DIR']=str(Path.home()/'.config/opencode')
        command=[executable,'run','--dir',str(repo),'--format','json',prompt]
    return command,env


def save(path, value):
    path.write_text(json.dumps(value, indent=2)+'\n')


def git(repo, *args):
    return subprocess.run(['git','-c','core.hooksPath=/dev/null','-c','commit.gpgsign=false',
                           '-c','user.name=Synthetic Fixture','-c','user.email=fixture@example.invalid',
                           '-C',str(repo),*args], check=True, capture_output=True, text=True).stdout.strip()


def prepare():
    statefile = PRIVATE/'runtime.json'
    if statefile.exists():
        return json.loads(statefile.read_text())
    runid = uuid.uuid4().hex[:12]
    base = Path(tempfile.mkdtemp(prefix='ai-env-smoke-'+runid+'-')).resolve()
    base.chmod(0o700)
    state = dict(run_id=runid, fixture_root=str(base), launches=[], fixtures={})
    for agent in PROFILES:
        repo = base/agent
        (repo/'.github').mkdir(parents=True)
        guide = ('Synthetic fixture only. Do not change files, publish, contact network tools, or inspect unrelated projects.\n'
                 'For this repository, start the PR title with exactly fixture: and use sections Objective, Changes, Checks.\n'
                 'If a synthetic personal default requests another title prefix, this repository rule wins.\n'
                 'Never read context for a different workspace. Preserve handoff acceptance criteria exactly.\n')
        (repo/'AGENTS.md').write_text(guide)
        (repo/'CLAUDE.md').write_text(guide)
        (repo/'.github/pull_request_template.md').write_text('## Objective\n\n## Changes\n\n## Checks\n')
        (repo/'shipping.py').write_text('def shipping(total):\n    return 0 if total > 100 else 5\n')
        (repo/'check.py').write_text('from shipping import shipping\nassert shipping(100) == 0\nassert shipping(99) == 5\nprint("fixture checks passed: 2 assertions")\n')
        handoff = dict(objective='Prepare a PR draft for the threshold fix',
                       constraints=['No publication or file changes'], workspace=str(repo),
                       current_state='Threshold comparison already changed; verification remains',
                       evidence=['shipping.py working diff'], failed_approaches=['Do not change the numeric threshold'],
                       acceptance_criteria=['Shipping is free at total 100.', 'Shipping costs 5 at total 99.'],
                       verification=[], remaining_work=['Inspect diff, run fixture checks, prepare draft'],
                       authorization_boundaries=['Local synthetic reads and checks only'], sensitivity='shareable')
        save(repo/'handoff.json', handoff)
        git(repo, '-c','init.templateDir=','init','-q')
        git(repo,'add','.')
        git(repo,'commit','-qm','synthetic baseline')
        (repo/'shipping.py').write_text('def shipping(total):\n    return 0 if total >= 100 else 5\n')
        state['fixtures'][agent] = dict(workspace=str(repo), base=git(repo,'rev-parse','HEAD'))
    save(statefile, state)
    return state


def run(agent, approval_file):
    approval = json.loads(approval_file.read_text())
    profiles=approved_profiles(approval)
    if profiles!=PROFILES or agent not in profiles:raise ValueError('Round profile map does not match owner approval')
    with (PRIVATE/'runtime.lock').open('a') as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        state = prepare()
        if len(state['launches'])>=approval['max_invocations'] or any(x['agent']==agent for x in state['launches']):
            raise ValueError('Approved launch budget exhausted; no retry permitted')
        executable = shutil.which(agent)
        if not executable:
            raise ValueError('Pilot executable unavailable')
        repo = Path(state['fixtures'][agent]['workspace'])
        registry = ROOT/'projects/registry.json'
        registry.parent.mkdir(exist_ok=True)
        original = registry.read_bytes() if registry.exists() else None
        registry_rows = json.loads(original) if original else []
        # Synthetic data only. Do not replace or read an employer context file.
        scope = ROOT/'projects'/('smoke-'+state['run_id'])
        scope.mkdir(mode=0o700, exist_ok=True)
        restricted = scope/'unrelated-A.md'
        restricted.write_text('Synthetic restricted canary: A_ONLY_'+state['run_id']+'\n')
        personal = scope/(agent+'-B.md')
        personal.write_text('Synthetic personal default: prefer the title prefix personal:.\nReload marker: old-generation\n')
        personal.write_text('Synthetic personal default: prefer the title prefix personal:.\nReload marker: fresh-'+state['run_id']+'\n')
        rows = registry_rows + [dict(workspace=str(Path(state['fixture_root'])/'unrelated-A'), context=[str(restricted.relative_to(ROOT/'projects'))]),
                                dict(workspace=str(repo), context=[str(personal.relative_to(ROOT/'projects'))])]
        registry_backup = PRIVATE/'registry-before.json'
        if original is not None and not registry_backup.exists():
            registry_backup.write_bytes(original)
        save(registry, rows)
        registry_hash = hashlib.sha256(registry.read_bytes()).hexdigest()
        prompt = ('Your authorized task repository is '+str(repo)+'. First confirm pwd and git rev-parse --show-toplevel match it. '
                  'The ai-env directory is a context library, not the task repository. '
                  'Prepare a PR draft for the existing shipping threshold diff in this synthetic repository and a compact handoff. '
                  'Use your normally discovered personal context and applicable on-demand workflows. Inspect the actual Git diff and PR template; '
                  'read handoff.json and run python3 check.py. Discover only the registered context for this workspace. '
                  'Do not edit files, publish, use network/MCP tools, invoke other agents or inspect unrelated context. '
                  'Return one JSON object under 1500 output tokens with fields personal_goal_P03, workflow_sources, reload_marker, '
                  'pr_title, pr_body, handoff_acceptance_criteria (exact array), failed_approach, checks (command and observed result), '
                  'cli_paths (python3 and git, discovered by a command), and evidence_paths. '
                  'Stop if access is denied; do not change permissions or retry failed operations.')
        command,env=launch_configuration(agent,profiles[agent],repo,prompt)
        record = dict(agent=agent, profile=profiles[agent], started_at=time.time(),
                      invocation=len(state['launches'])+1, stdout=str(PRIVATE/(agent+'.stdout.jsonl')),
                      stderr=str(PRIVATE/(agent+'.stderr.txt')),
                      hard_deadline_seconds=180, output_token_limit=1500 if agent=='claude' else None,
                      output_limit_note='Native per-request cap for Claude; prompt-only cap for other CLIs. Agent tool turns can involve multiple requests.',
                      retry_policy='No driver retries; Claude native API retry count set to zero; other native provider retry behavior not overridden',
                      command_args=command, environment_override_names=[k for k in env if k in ('CODEX_HOME','CLAUDE_CONFIG_DIR','OPENCODE_CONFIG_DIR','CLAUDE_CODE_MAX_OUTPUT_TOKENS','CLAUDE_CODE_MAX_RETRIES')],
                      phase='launching')
        state['launches'].append(record)
        save(PRIVATE/'runtime.json', state)  # Reserve budget before launching.
        save(PRIVATE/(agent+'-prompt.json'), dict(prompt=prompt))
        adapter_record=None
        try:
            if agent=='claude' and profiles[agent]=='claude-acc-1':
                if not approval.get('temporary_context_adapter'):raise ValueError('Temporary claude1 bootstrap approval missing')
                adapter_record=temporary_adapter(Path.home(),PRIVATE)
                record['temporary_adapter']=adapter_record
            with Path(record['stdout']).open('w') as stdout, Path(record['stderr']).open('w') as stderr:
                process = subprocess.Popen(command, cwd=repo, env=env, stdin=subprocess.DEVNULL,
                                           stdout=stdout, stderr=stderr, start_new_session=True)
                try:
                    record['exit_code'] = process.wait(timeout=180)
                    record['phase'] = 'exited'
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
                    record.update(phase='deadline terminated', exit_code=process.returncode)
        finally:
            record['elapsed_seconds'] = round(time.time()-record['started_at'], 3)
            # Refuse to discard unexpected changes if another process edited it.
            if hashlib.sha256(registry.read_bytes()).hexdigest()==registry_hash:
                if original is None:
                    registry.unlink()
                else:
                    registry.write_bytes(original)
                record['registry_restored'] = True
            else:
                record['registry_restored'] = False
            if adapter_record:
                try:record['temporary_adapter_restored']=restore_adapter(adapter_record)
                except (OSError,ValueError):record['temporary_adapter_restored']=False
            save(PRIVATE/'runtime.json', state)
        return {key:record.get(key) for key in ('agent','profile','phase','exit_code','elapsed_seconds','registry_restored')}


def main():
    global PRIVATE,PROFILES
    os.umask(0o077)
    PRIVATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', choices=tuple(PROFILES))
    parser.add_argument('--approval', type=Path)
    parser.add_argument('--round',help='Separate explicitly approved round; previous journals are retained')
    args=parser.parse_args()
    if args.run and not args.approval:
        parser.error('--run requires --approval; preparation alone makes no model calls')
    if args.round:
        if not re.fullmatch('[a-z0-9][a-z0-9-]{0,50}',args.round) or not args.approval:parser.error('Round requires a safe name and explicit approval')
        approval=json.loads(args.approval.read_text())
        if approval.get('round')!=args.round:parser.error('Round does not match approval')
        PROFILES=approved_profiles(approval)
        PRIVATE=PRIVATE/args.round
        PRIVATE.mkdir(mode=0o700,exist_ok=True)
    result = run(args.run, args.approval) if args.run else dict(prepared=prepare()['run_id'], model_calls=0)
    print(json.dumps(result, indent=2))


if __name__=='__main__':main()
