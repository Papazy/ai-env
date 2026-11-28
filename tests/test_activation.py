#!/usr/bin/env python3
"""Regression checks for recovery and scoped context; no model invocations."""
import contextlib
import io
import json
import stat
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bin'))
import adapters as ad
import context as context_helper
import environment as env
import prepare_rollout as rollout
import prepare_capabilities as capabilities
import runtime_smoke as smoke


def fixture(temp):
    root,home=Path(temp).resolve()/'canonical',Path(temp).resolve()/'home'
    root.mkdir()
    for relative in ad.TARGETS.values():
        path=home/relative;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text('Preserve original scoped guidance\n');path.chmod(0o640)
    return root,home


class Activation(unittest.TestCase):
    def test_smoke_launch_pins_workspace_and_matches_claude1_wrapper(self):
        repo=Path('/synthetic/fixture')
        with patch.object(smoke.shutil,'which',return_value='/native/agent'),patch.dict(smoke.os.environ,{'PWD':'/wrong-parent','ANTHROPIC_API_KEY':'synthetic-value'}):
            command,environment=smoke.launch_configuration('opencode','opencode',repo,'synthetic prompt')
            self.assertEqual(command[command.index('--dir')+1],str(repo))
            self.assertEqual(environment['PWD'],str(repo))
            command,environment=smoke.launch_configuration('claude','claude-acc-1',repo,'synthetic prompt')
            self.assertNotIn('ANTHROPIC_API_KEY',environment)
            self.assertTrue(environment['CLAUDE_CONFIG_DIR'].endswith('/.claude-acc-1'))
            self.assertEqual(environment['CLAUDE_CODE_MAX_OUTPUT_TOKENS'],'1500')

    def test_followup_approval_is_scoped_and_does_not_expand_launch_count(self):
        approval=dict(owner_approved=True,profiles={'claude':'claude-acc-1','opencode':'opencode'},max_invocations=2,max_seconds_per_invocation=180)
        self.assertEqual(smoke.approved_profiles(approval),approval['profiles'])
        approval['max_invocations']=3
        with self.assertRaises(ValueError):smoke.approved_profiles(approval)
        approval['max_invocations']=2;approval['profiles']['claude']='claude-acc-27'
        with self.assertRaises(ValueError):smoke.approved_profiles(approval)

    def test_exhausted_initial_round_is_not_reset_by_driver(self):
        with tempfile.TemporaryDirectory() as temp:
            private=Path(temp).resolve()
            initial={'launches':[{'agent':x} for x in ['claude','codex','opencode']]}
            (private/'runtime.json').write_text(json.dumps(initial))
            approval=private/'approval.json';approval.write_text(json.dumps(dict(owner_approved=True,max_invocations=3,max_seconds_per_invocation=180)))
            with patch.object(smoke,'PRIVATE',private),patch.object(smoke.subprocess,'Popen',side_effect=AssertionError('must not invoke')):
                with self.assertRaises(ValueError):smoke.run('claude',approval)
            self.assertEqual(json.loads((private/'runtime.json').read_text()),initial)

    def test_temporary_claude1_adapter_restores_absence_and_existing_mode(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);private=root/'private';private.mkdir()
            folder=home/'.claude-acc-1';folder.mkdir();target=folder/'CLAUDE.md'
            with patch.object(smoke,'ROOT',root):
                record=smoke.temporary_adapter(home,private)
                self.assertIn(ad.BEGIN,target.read_bytes())
                self.assertTrue(smoke.restore_adapter(record));self.assertFalse(target.exists())
                target.write_text('Existing owner guidance\n');target.chmod(0o640)
                record=smoke.temporary_adapter(home,private)
                self.assertTrue(smoke.restore_adapter(record))
            self.assertEqual(target.read_text(),'Existing owner guidance\n')
            self.assertEqual(stat.S_IMODE(target.stat().st_mode),0o640)

    def test_temporary_claude1_adapter_does_not_discard_owner_edits(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);private=root/'private';private.mkdir()
            folder=home/'.claude-acc-1';folder.mkdir();target=folder/'CLAUDE.md'
            with patch.object(smoke,'ROOT',root):record=smoke.temporary_adapter(home,private)
            target.write_bytes(target.read_bytes()+b'Owner correction\n')
            with self.assertRaises(ValueError):smoke.restore_adapter(record)
            self.assertIn(b'Owner correction',target.read_bytes())
    def test_direct_cli_creates_private_state_on_first_apply(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            with patch.object(ad,'ROOT',root),patch.object(Path,'home',return_value=home),patch.object(sys,'argv',['adapters.py','apply']),contextlib.redirect_stdout(io.StringIO()):
                ad.main()
            self.assertEqual(env.active(root)['phase'],'active')
            self.assertTrue(env.expectations(root,home)['valid'])

    def test_rollback_does_not_need_manifest_or_scanner(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);ad.apply(root,home)
            (root/'capabilities.json').write_text('malformed intentionally')
            with patch.object(env,'ROOT',root),patch.object(Path,'home',return_value=home),patch.object(sys,'argv',['ai-env','rollback']),patch.object(env,'collect',side_effect=AssertionError('must not scan')),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(env.main(),0)
            self.assertEqual(env.active(root)['phase'],'rolled_back')
            for relative in ad.TARGETS.values():self.assertEqual((home/relative).read_text(),'Preserve original scoped guidance\n')

    def test_no_transaction_rollback_is_noop_without_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            with patch.object(env,'ROOT',root),patch.object(Path,'home',return_value=home),patch.object(sys,'argv',['ai-env','rollback']),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(env.main(),0)
            self.assertFalse((root/'adapters/private').exists())

    def test_explicit_record_creates_private_directory_without_activating(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            (root/'capabilities.json').write_bytes((ROOT/'capabilities.json').read_bytes())
            with patch.object(env,'ROOT',root),patch.object(Path,'home',return_value=home),patch.object(sys,'argv',['ai-env','status','--record']),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(env.main(),0)
            self.assertTrue((root/'adapters/private/parity-snapshot.json').is_file())
            self.assertFalse((root/'adapters/private/active.json').exists())

    def test_direct_apply_and_rollback_reject_journal_write_scope_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);ad.apply(root,home)
            outside=home/'unrelated.md';outside.write_text('Do not modify')
            state=env.active(root);state['entries'][0]['target']=str(outside)
            ad.save(root/'adapters/private/active.json',state)
            for operation in (ad.apply,ad.rollback):
                with self.assertRaises(ValueError):operation(root,home)
            self.assertEqual(outside.read_text(),'Do not modify')

    def test_permissions_are_not_silently_restored_over_owner_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);ad.apply(root,home)
            path=home/ad.TARGETS['claude'];path.chmod(0o400)
            for operation in (ad.apply,ad.rollback):
                with self.assertRaises(ValueError):operation(root,home)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o400)

    def test_concurrent_edit_during_rollback_retains_recovery_state(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);ad.apply(root,home)
            state=env.active(root);first=Path(state['entries'][0]['target']);second=Path(state['entries'][1]['target'])
            atomic=ad.atomic
            def race(path,data,mode=0o600):
                atomic(path,data,mode)
                if path==first:second.write_bytes(second.read_bytes()+b'Concurrent owner edit\n')
            with patch.object(ad,'atomic',side_effect=race):
                with self.assertRaises(ValueError):ad.rollback(root,home)
            self.assertEqual(env.active(root)['phase'],'active')
            self.assertIn(b'Concurrent owner edit',second.read_bytes())

    def test_registry_rejects_ambiguous_or_malformed_scope(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp).resolve();(root/'projects').mkdir()
            invalid=[{'workspace':'','context':[]},{'workspace':'relative','context':[]},
                     {'workspace':str(root/'A'),'context':'private.md'}]
            for row in invalid:
                (root/'projects/registry.json').write_text(json.dumps([row]))
                with self.assertRaises(ValueError):context_helper.project_context(root,root/'B')
            row={'workspace':str(root/'A'),'context':[]}
            (root/'projects/registry.json').write_text(json.dumps([row,row]))
            with self.assertRaises(ValueError):context_helper.project_context(root,root/'A')

    def test_handoff_rejects_blank_acceptance_and_non_object_check(self):
        row=json.loads((ROOT/'tasks/handoff-template.json').read_text())
        row.update(objective='Fixture',workspace='/synthetic',current_state='Review',acceptance_criteria=[' '])
        with self.assertRaises(ValueError):context_helper.validate_handoff(row)
        row['acceptance_criteria']=['Exact fixture requirement'];row['verification']=['claimed pass']
        with self.assertRaises(ValueError):context_helper.validate_handoff(row)

    def test_rollout_groups_shared_targets_and_staging_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            original=home/'.codex/AGENTS.md';original.parent.mkdir();original.write_text('Shared original\n')
            slots=home/'Library/Application Support/orca'
            for suffix in ['codex-accounts/slot-a/home','codex-accounts/slot-b/home','codex-runtime-home/home']:
                path=slots/suffix;path.mkdir(parents=True);(path/'AGENTS.md').symlink_to(original)
            (home/'.claude-acc-1').mkdir()
            first=rollout.stage(root,home,{})
            second=rollout.stage(root,home,{})
            self.assertEqual(first['plan_id'],second['plan_id'])
            self.assertEqual(first['physical_targets'],2)
            self.assertEqual(first['namespaces'],5)
            self.assertEqual(second['staged_files_changed'],0)
            self.assertEqual(original.read_text(),'Shared original\n')
            self.assertFalse((home/'.claude-acc-1/CLAUDE.md').exists())

    def test_planned_bytes_restore_exactly_on_synthetic_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            (home/'.claude-acc-1').mkdir()
            original=home/'.codex/AGENTS.md';original.parent.mkdir();original.write_text('Original bytes\n');original.chmod(0o640)
            plan,rows=rollout.build(root,home,{})
            self.assertTrue(rollout.verify_sources(plan))
            for row in rows:
                path=Path(row['target'])
                ad.atomic(path,row['_after'],row['mode'])
                self.assertEqual(ad.sha(path.read_bytes()),row['after'])
            with self.assertRaises(ValueError):rollout.verify_sources(plan)
            # The proposed rollback uses the already-tested atomic primitive.
            for row in rows:
                path=Path(row['target'])
                if row['before'] is None:path.unlink()
                else:ad.atomic(path,row['_before'],row['mode'])
            self.assertTrue(rollout.verify_sources(plan))
            self.assertEqual(original.read_text(),'Original bytes\n')
            self.assertEqual(stat.S_IMODE(original.stat().st_mode),0o640)

    def test_rollout_rejects_stale_aliases(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            original=home/'.codex/AGENTS.md';original.parent.mkdir();original.write_text('Before')
            plan,rows=rollout.build(root,home,{})
            original.write_text('Owner changed it')
            with self.assertRaises(ValueError):rollout.verify_sources(plan)

    def test_native_capability_staging_has_no_profile_side_effects(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            shutil.copytree(ROOT/'adapters/templates',root/'adapters/templates')
            import native_context
            for name in native_context.generate(ROOT)['sources']:
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/name).read_bytes())
            first=capabilities.prepare(root);second=capabilities.prepare(root)
            self.assertEqual(first['staged_files'],10)
            self.assertEqual(second['files_changed'],0)
            output=root/'adapters/private/capability-proposal/mcp'
            import tomllib
            codex=tomllib.loads((output/'codex.mcp.toml').read_text())
            opencode=json.loads((output/'opencode.mcp.json').read_text())
            claude=json.loads((output/'claude.mcp.json').read_text())
            self.assertFalse(codex['mcp_servers']['context7']['enabled'])
            self.assertFalse(opencode['mcp']['context7']['enabled'])
            self.assertEqual(claude['mcpServers']['context7']['type'],'http')
            self.assertFalse((home/'.claude/skills').exists())
            for skill in (root/'adapters/templates/skills').glob('*/SKILL.md'):
                header=skill.read_text().split('---',2)[1]
                fields=dict(line.split(':',1) for line in header.strip().splitlines())
                self.assertEqual(set(fields),{'name','description'})
                self.assertEqual(fields['name'].strip(),skill.parent.name)
                self.assertTrue(1<=len(fields['description'].strip())<=1024)
if __name__=='__main__':unittest.main(verbosity=2)
