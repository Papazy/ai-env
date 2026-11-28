#!/usr/bin/env python3
"""Local capability manager. Sync is restricted to the existing three pilots."""
import argparse
import fcntl
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.dont_write_bytecode = True  # Read-only and dry-run commands must not create caches.
import adapters
import environment_scan as scanner

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = {'claude': 'claude', 'codex': 'codex-acc-2', 'opencode': 'opencode'}
IDENTITY = {'authentication', 'credentials', 'provider_routing', 'subscriptions', 'session_databases', 'usage_limits', 'model_selection'}


def load_manifest(root):
    data = json.loads((root/'capabilities.json').read_text())
    if data.get('schema_version') != 1 or data.get('approved_primary_profiles') != PRIMARY:
        raise ValueError('Manifest cannot expand the approved three-profile rollout')
    if not IDENTITY.issubset(set(data.get('identity_exclusions', []))):
        raise ValueError('Identity exclusions must remain intact')
    if data.get('rollout', {}).get('additional_profile_approval') is not None:
        raise ValueError('Additional rollout requires a separately reviewed implementation; this manager only handles the three pilots')
    statuses = {'required', 'optional', 'incompatible', 'unverified'}
    for section in ('shared_context', 'workflows', 'cli_tools', 'verification', 'agent_exceptions', 'profile_exceptions'):
        for row in data[section]:
            if row['status'] not in statuses:
                raise ValueError('Unknown capability status')
            if 'path' in row:
                candidate = (root/row['path']).resolve()
                if not candidate.is_relative_to(root.resolve()):
                    raise ValueError('Canonical capability path escapes root')
    if data['portable_skills']['approved']:
        raise ValueError('Native skill rollout is not approved in this manager version')
    return data


def active(root):
    path = root/'adapters/private/active.json'
    return json.loads(path.read_text()) if path.is_file() else None


def expectations(root, home):
    state = active(root)
    if not state:
        return dict(phase='not applied', checks=[], valid=False)
    adapters.validate_plan(state,root,home)
    checks = []
    for row in state['entries']:
        target = Path(row['target'])
        backup = Path(row['backup'])
        try:
            adapters.safe_target(target)
            before = backup.read_bytes()
            current = target.read_bytes()
            baseline_valid = scanner.digest(before) == row['before']
            adapter_valid = scanner.digest(before+adapters.block(row['agent'], root)) == row['after']
            recognized = scanner.digest(current) in (row['before'], row['after'])
            enabled = scanner.digest(current) == row['after']
            checks.append(dict(agent=row['agent'], profile=PRIMARY[row['agent']],
                               baseline_intact=baseline_valid, adapter_definition_intact=adapter_valid,
                               recognized_content=recognized, enabled=enabled,
                               mode_preserved=target.stat().st_mode & 0o777 == row['mode'],
                               single_block=current.count(adapters.BEGIN)==current.count(adapters.END)==1 if enabled else None))
        except OSError:
            checks.append(dict(agent=row['agent'], profile=PRIMARY[row['agent']], error='target or backup unavailable'))
    valid = all(r.get('baseline_intact') and r.get('adapter_definition_intact') and r.get('recognized_content') and r.get('mode_preserved') for r in checks)
    return dict(phase=state['phase'], checks=checks, valid=valid)


def canonical_files(root, manifest):
    rows = []
    for section in ('shared_context', 'workflows', 'verification'):
        for item in manifest[section]:
            if 'path' not in item:
                continue
            path = root/item['path']
            rows.append(dict(id=item['id'], status=item['status'], present=path.is_file(),
                             sha256=scanner.digest(path.read_bytes()) if path.is_file() else None))
    return rows


def stage_plan(root, home, snapshot):
    rows = []
    for profile in snapshot['profiles']:
        agent = profile['agent']
        primary = PRIMARY.get(agent) == profile['id']
        filename = 'CLAUDE.md' if agent == 'claude' else 'AGENTS.md' if agent in ('codex', 'opencode') else None
        instruction = next((r for r in profile['instructions'] if r.get('filename') == filename), None)
        status = 'approved primary' if primary else 'deferred: installation/version unverified' if agent == 'antigravity' else 'staged: owner approval and runtime validation required'
        rows.append(dict(profile=profile['id'], agent=agent, status=status,
                         preview_file=profile['id']+'.md' if filename and not primary else None,
                         proposed_operation='append managed bootstrap only' if filename else 'none',
                         source_present=instruction is not None,
                         source_is_symlink=instruction.get('symlink') if instruction else None,
                         source_physical_id=instruction.get('physical_id') if instruction else None,
                         missing_source_policy='future reviewed create; never create profile files during staging',
                         owner_approval='Foundation v1 pilot request' if primary else None))
    return rows


def diff(snapshot, manifest, expectation):
    primary = set(manifest['approved_primary_profiles'].values())
    findings = []
    for profile in snapshot['profiles']:
        managed = sum(i.get('managed_complete', False) for i in profile['instructions'])
        if profile['id'] in primary:
            findings.append(dict(profile=profile['id'], dimension='canonical context and workflows',
                                 classification='resolved at file level' if managed == 1 else 'repairable managed gap' if managed == 0 else 'unexplained drift',
                                 observation='one managed entry point' if managed == 1 else 'expected primary entry point absent or duplicated'))
        elif managed:
            findings.append(dict(profile=profile['id'], dimension='activation', classification='unexplained drift', observation='managed entry point outside approved pilot scope; review without automatic deletion'))
        else:
            findings.append(dict(profile=profile['id'], dimension='canonical context and workflows', classification='intentional staged gap', observation='not activated; rollout approval required'))
        for item in profile['configurations']:
            if item.get('parse') != 'parsed':
                findings.append(dict(profile=profile['id'], dimension='configuration validity', classification='unresolved', observation='configuration parse unavailable', evidence=item['evidence']))
    # The catalog is an observation baseline, not a deployment specification.
    # Report changes even when all profiles drift together; never re-enable them.
    catalog = manifest['mcp_definitions'].get('catalog', [])
    expected_mcp = {}
    for server in catalog:
        for variant in server.get('variants', []):
            for profile_id in variant.get('profiles', [variant.get('profile')]):
                if profile_id:
                    expected_mcp.setdefault(profile_id, set()).add((server['id'], variant['transport'], variant['executable'], variant['configured_enabled']))
    for profile in snapshot['profiles']:
        actual = {(s['id'], s['transport'], s['executable'], s['configured_enabled']) for c in profile['configurations'] for s in c.get('mcp', [])}
        expected = expected_mcp.get(profile['id'], set())
        if catalog and actual != expected:
            findings.append(dict(profile=profile['id'], dimension='MCP catalog baseline',
                                 classification='unexplained difference; preserve pending owner review',
                                 added_metadata_definitions=len(actual-expected),
                                 missing_metadata_definitions=len(expected-actual),
                                 observation='stored metadata changed since canonical catalog; no automatic MCP changes'))
    # Compare same-agent profiles, preserving the raw definitions. Differences
    # are not called accidental: owner intent and effective precedence are unknown.
    for agent in sorted({p['agent'] for p in snapshot['profiles']}):
        population = [p for p in snapshot['profiles'] if p['agent']==agent and p['present']]
        if len(population)<2:
            continue
        dimensions = {}
        for p in population:
            configs = p['configurations']
            dimensions[p['id']] = dict(
                skills=sorted({s['sha256'] for s in p['skills'] if 'sha256' in s}),
                mcp=sorted({(s['id'], s['configured_enabled'], s['transport']) for c in configs for s in c.get('mcp', [])}),
                hooks=[c['hooks']['fingerprint'] for c in configs if 'hooks' in c and c['hooks']['handlers']],
                plugins=[c['plugins']['fingerprint'] for c in configs if 'plugins' in c and any(c['plugins'][k] for k in ('enabled','disabled','package_entries'))],
                permissions=[c['policy']['fingerprint'] for c in configs if c.get('policy', {}).get('configured')],
                context=[c['context']['fingerprint'] for c in configs if c.get('context', {}).get('control_count') or c.get('context', {}).get('instruction_patterns') is not None])
        for dimension in ('skills', 'mcp', 'hooks', 'plugins', 'permissions', 'context'):
            groups = {}
            for profile_id, values in dimensions.items():
                fingerprint = scanner.digest(sorted(values[dimension]))
                groups.setdefault(fingerprint, []).append(profile_id)
            if len(groups)>1:
                findings.append(dict(agent=agent, dimension=dimension,
                                     classification='unexplained difference; preserve pending owner review',
                                     profile_groups=list(groups.values()),
                                     observation='different stored definitions; effective merged configuration and runtime availability unverified'))
    if not expectation['valid']:
        findings.append(dict(dimension='primary transaction integrity', classification='unresolved', observation='one or more managed files/journal checks failed or adapters have not been applied'))
    return findings


def collect(root, home, manifest, environ=None):
    snapshot = scanner.scan(home, manifest, environ)
    expectation = expectations(root, home)
    snapshot.update(collected_at=datetime.now(timezone.utc).isoformat(),
                    manifest_sha256=scanner.digest((root/'capabilities.json').read_bytes()),
                    primary=expectation, canonical=canonical_files(root, manifest))
    snapshot['staging'] = stage_plan(root, home, snapshot)
    # Live observations belong to ignored local state, not the public manifest.
    comparison_manifest = json.loads(json.dumps(manifest))
    local_catalog = manifest['mcp_definitions'].get('local_catalog')
    if local_catalog:
        path=(root/local_catalog).resolve()
        if not path.is_relative_to((root/'adapters/private').resolve()):
            raise ValueError('MCP observation catalog must stay private')
        if path.is_file():
            comparison_manifest['mcp_definitions']['catalog']=json.loads(path.read_text())
    snapshot['findings'] = diff(snapshot, comparison_manifest, expectation)
    for item in snapshot['canonical']:
        if item['status']=='required' and not item['present']:
            snapshot['findings'].append(dict(dimension='manifest capability', classification='unresolved', capability=item['id'], observation='required canonical file missing'))
    for tool in snapshot['tools']:
        if tool['status']=='required' and not tool['found']:
            snapshot['findings'].append(dict(dimension='manifest CLI prerequisite', classification='unresolved', capability=tool['id'], observation='required executable absent from current PATH'))
    return snapshot


def doctor(snapshot):
    errors, warnings = [], []
    for item in snapshot['canonical']:
        if item['status']=='required' and not item['present']:
            errors.append('missing canonical capability: '+item['id'])
    for tool in snapshot['tools']:
        if not tool['found']:
            (errors if tool['status']=='required' else warnings).append('CLI absent from current PATH: '+tool['command'])
    if sys.version_info < (3,11):
        errors.append('Python 3.11 or newer required')
    if not snapshot['primary']['valid']:
        errors.append('primary transaction integrity invalid or absent')
    for item in snapshot['primary']['checks']:
        if not item.get('enabled'):
            errors.append('primary adapter inactive: '+item['profile'])
    for profile in snapshot['profiles']:
        if not profile['present']:
            warnings.append('namespace absent: '+profile['id'])
        for item in profile['configurations']:
            if item.get('parse')!='parsed':
                warnings.append('configuration parse unavailable: '+profile['id']+' '+item['evidence'])
        warnings.extend(profile['id']+': '+message for message in profile['skill_scan_errors'])
    if any(f['classification']=='unexplained drift' for f in snapshot['findings']):
        errors.append('unexpected managed adapter presence; owner review required')
    warnings += ['agent-runtime parity not certified; consult runtime evidence rather than this file check',
                 'portable native skill registrations and MCP connections are not certified',
                 'staged profile activation intentionally withheld']
    return dict(errors=errors, warnings=warnings, passed=not errors)


def sync(root, home, manifest, snapshot, dry=False):
    # No configurable write targets, no provider/config/permission synchronization.
    if not all(c['present'] for c in snapshot['canonical'] if c['status']=='required'):
        raise ValueError('Required canonical files missing')
    if any(f['classification']=='unexplained drift' for f in snapshot['findings']):
        raise ValueError('Unexpected managed adapter state requires owner review')
    if active(root) and not snapshot['primary']['valid']:
        raise ValueError('Primary transaction integrity invalid')
    plan = snapshot['staging']
    if dry:
        return dict(action='sync', dry_run=True, primary=adapters.apply(root, home, True),
                    staging=plan, activates_additional_profiles=False,
                    unchanged=['identity', 'MCP', 'skills', 'hooks', 'plugins', 'permissions', 'model selection'])
    private = root/'adapters/private'
    private.mkdir(parents=True, exist_ok=True)
    with (private/'apply.lock').open('a') as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        # Revalidate transaction after acquiring the same lock as adapters.py.
        if active(root) and not expectations(root, home)['valid']:
            raise ValueError('Primary transaction changed before sync')
        result = adapters.apply(root, home)
        staged = private/'staged'
        staged.mkdir(mode=0o700, exist_ok=True)
        count = 0
        for row in plan:
            if not row['preview_file']:
                continue
            path = staged/row['preview_file']
            content = b'<!-- STAGED PREVIEW ONLY: NOT AN ACTIVE PROFILE INSTRUCTION -->\n'+adapters.block(row['agent'], root)
            if not path.exists() or path.read_bytes()!=content:
                adapters.atomic(path, content)
                count += 1
        adapters.save(private/'parity-stage-plan.json', plan)
    return dict(action='sync', primary=result, staged_previews_changed=count,
                activates_additional_profiles=False)


def main():
    if len(sys.argv)>1 and sys.argv[1]=='rollout':
        import rollout
        sys.argv.pop(1)
        return rollout.main()
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('status','doctor','diff','sync','verify','rollback'))
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--record', action='store_true', help='write local private metadata snapshot; never raw configuration')
    args = parser.parse_args()
    if args.dry_run and args.action not in ('sync','rollback'):
        parser.error('--dry-run applies only to sync or rollback')
    if args.record and (args.dry_run or args.action in ('sync','rollback')):
        parser.error('--record is for read-only status, doctor, diff or verify')
    home = Path.home().absolute()
    try:
        # Recovery must work even if the manifest or an optional profile is broken.
        # Direct adapters.rollback performs the same scope/hash/backup validation.
        if args.action=='rollback':
            state=active(ROOT)
            if not state or args.dry_run:
                result=adapters.rollback(ROOT,home,args.dry_run)
            else:
                with (ROOT/'adapters/private/apply.lock').open('a') as lock:
                    fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
                    result=adapters.rollback(ROOT,home)
            print(json.dumps(result,indent=2))
            return 0
        native_journals=[]
        for path in (ROOT/'adapters/private/native-rollout').glob('*/journal.json'):
            if json.loads(path.read_text()).get('phase')!='rolled_back':native_journals.append(path)
        if native_journals:
            if len(native_journals)!=1:raise ValueError('Multiple active native rollouts require recovery review')
            import rollout
            ident=native_journals[0].parent.name
            state=rollout.inspect(ROOT,ident)
            if args.action=='sync':raise ValueError('Native rollout uses a new exact plan for source updates; use rollout plan/apply')
            if args.record:raise ValueError('Use exact-plan private recovery evidence for native status')
            expected='after_matches' if state['phase']=='active' else None
            passed=expected is not None and state['canonical_sources_current'] and state['implementation_current'] and all(r[expected] for r in state['entries'])
            print(json.dumps(dict(action=args.action,native_rollout=state,passed=passed,runtime='not certified by file checks'),indent=2))
            return 0 if passed or args.action in ('status','diff') else 1
        manifest = load_manifest(ROOT)
        snapshot = collect(ROOT, home, manifest)
        health = doctor(snapshot)
        if args.record:
            (ROOT/'adapters/private').mkdir(parents=True,exist_ok=True,mode=0o700)
            adapters.save(ROOT/'adapters/private/parity-snapshot.json', snapshot)
        if args.action=='sync':
            result = sync(ROOT, home, manifest, snapshot, args.dry_run)
        elif args.action=='doctor':
            result = health
        elif args.action=='diff':
            result = dict(findings=snapshot['findings'], automatic_fix_scope='approved primary instruction blocks only')
        else:
            result = dict(action=args.action, profiles=[dict(id=p['id'], agent=p['agent'], present=p['present'],
                          managed_entry_points=sum(i.get('managed_complete',False) for i in p['instructions']), runtime=p['runtime']) for p in snapshot['profiles']],
                          primary=snapshot['primary'], health=health,
                          canonical_capabilities=len(snapshot['canonical']),
                          runtime_validation='not assessed by this command; see runtime report', model_calls=0)
        print(json.dumps(result, indent=2))
        if args.action in ('doctor','verify') and not health['passed']:
            return 1
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        # Exceptions can contain source paths/values. Keep terminal output bounded.
        detail=str(error) if isinstance(error,ValueError) and not isinstance(error,json.JSONDecodeError) else 'Inspect local configuration structure and deterministic tests.'
        print(json.dumps(dict(action=args.action, error=type(error).__name__, message='Operation refused: '+detail)))
        return 2


if __name__=='__main__':
    sys.exit(main())
