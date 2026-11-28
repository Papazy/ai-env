#!/usr/bin/env python3
"""Exact-plan rollout acceptance tests; synthetic homes, no model/service calls."""
import contextlib
import io
import json
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bin'))
import adapters
import environment
import native_context as native
import rollout


def fixture(temp):
    base=Path(temp).resolve();root=base/'canonical';home=base/'home'
    root.mkdir();home.mkdir()
    generated=native.generate(ROOT)
    for name in generated['sources']:
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/name).read_bytes())
    for name in ['.claude','.claude-acc-1','.claude-acc-2','.codex','.codex-acc-2','.codex-acc-3','.codex-acc-27','.config/opencode']:
        (home/name).mkdir(parents=True,exist_ok=True)
    for name in ['.claude/CLAUDE.md','.codex/AGENTS.md','.codex-acc-2/AGENTS.md','.config/opencode/AGENTS.md']:
        path=home/name;path.write_bytes(b'Original owner instructions\n');path.chmod(0o640)
    # Preserve old pilot adapters exactly on their currently approved files.
    for agent,relative in adapters.TARGETS.items():
        path=home/relative;path.write_bytes(path.read_bytes()+adapters.block(agent,root))
    slot=home/'Library/Application Support/orca/codex-accounts/slot-a/home';slot.mkdir(parents=True)
    (slot/'AGENTS.md').symlink_to(home/'.codex/AGENTS.md')
    sentinel=home/'.claude-acc-1/settings.json';sentinel.write_text('{"permission":"ask","provider":"synthetic-private-route"}')
    return root,home


def capture(home):
    files={}
    for path in home.rglob('*'):
        if path.is_symlink():files[str(path.relative_to(home))]=('link',str(path.readlink()))
        elif path.is_file():files[str(path.relative_to(home))]=(path.read_bytes(),stat.S_IMODE(path.stat().st_mode))
    return files


class NativeRollout(unittest.TestCase):
    def test_generation_excludes_private_state_and_preserves_confirmed_standards(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            for name in ['projects/private.md','personal/review/restricted.md','adapters/private/credentials.json']:
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('PRIVATE_CANARY_DO_NOT_INJECT')
            data=native.generate(root);combined=data['global_block']+b''.join(data['skills'].values())
            self.assertNotIn(b'PRIVATE_CANARY_DO_NOT_INJECT',combined)
            self.assertNotIn(b'~/ai-env',combined)
            self.assertIn(b'Converse with the owner in Indonesian',data['global_block'])
            self.assertIn(b'PREF-06',data['global_block'])
            self.assertIn((ROOT/'standards/pr-writing.md').read_bytes().strip(),data['skills']['ai-env-pr'])
            self.assertIn((ROOT/'standards/writing.md').read_bytes().strip(),data['skills']['ai-env-pr'])
            self.assertIn((ROOT/'standards/ui-design.md').read_bytes().strip(),data['skills']['ai-env-ui'])
            self.assertLess(len(data['global_block']),4096)

    def test_apply_twice_exact_restore_and_shared_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);before=capture(home)
            plan=rollout.stage(root,home,environ={})
            self.assertEqual(rollout.stage(root,home,environ={})['id'],plan['id'])
            self.assertEqual(capture(home),before)
            preview=rollout.mutate(root,plan['id'],'apply',True,plan['id']);self.assertGreater(preview['files_to_change'],0)
            self.assertFalse((rollout.folder_for(root,plan['id'])/'journal.json').exists())
            self.assertEqual(capture(home),before)
            rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            self.assertEqual(rollout.mutate(root,plan['id'],'apply',approve=plan['id'])['files_changed'],0)
            self.assertTrue(all(r['after_matches'] for r in rollout.inspect(root,plan['id'])['entries']))
            self.assertTrue((home/'.claude/skills/ai-env-pr').is_symlink())
            self.assertEqual((home/'.claude-acc-1/skills/ai-env-pr/SKILL.md').resolve(),home/'.agents/skills/ai-env-pr/SKILL.md')
            # Live permission/provider configuration never participates in rollout.
            self.assertEqual((home/'.claude-acc-1/settings.json').read_text(),'{"permission":"ask","provider":"synthetic-private-route"}')
            rollout.mutate(root,plan['id'],'rollback')
            self.assertEqual(capture(home),before)
            self.assertFalse((home/'.agents').exists())
            self.assertEqual(rollout.mutate(root,plan['id'],'rollback')['files_changed'],0)

    def test_exact_approval_and_stale_plan_refuse_without_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});before=capture(home)
            for approval in (None,'0'*64):
                with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'apply',approve=approval)
            path=home/'.codex/AGENTS.md';path.write_bytes(path.read_bytes()+b'Owner change\n')
            edited=capture(home)
            with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            self.assertEqual(capture(home),edited)

    def test_corrupt_payload_and_plan_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});before=capture(home)
            folder=rollout.folder_for(root,plan['id']);row=next(r for r in plan['entries'] if r['after']['kind']=='file')
            payload=folder/(row['after']['sha256']+'.payload');payload.write_bytes(b'corrupt')
            with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            self.assertEqual(capture(home),before)
            (folder/'plan.json').write_text(json.dumps(dict(plan,permission_changes=['allow everything'])))
            with self.assertRaises(ValueError):rollout.load(root,plan['id'])

    def test_interrupted_apply_recovers_from_journal(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});before=capture(home)
            atomic=adapters.atomic;writes=[0]
            def fail(path,data,mode=0o600):
                if path.is_relative_to(home):
                    writes[0]+=1
                    if writes[0]==2:raise OSError('synthetic interruption')
                return atomic(path,data,mode)
            with patch.object(adapters,'atomic',side_effect=fail):
                with self.assertRaises(OSError):rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            self.assertEqual(rollout.inspect(root,plan['id'])['phase'],'prepared')
            rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            rollout.mutate(root,plan['id'],'rollback')
            self.assertEqual(capture(home),before)

    def test_rollback_survives_canonical_change_but_refuses_owner_target_edits(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});before=capture(home)
            rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            source=root/'personal/confirmed.md';source.write_text(source.read_text()+'\nNew owner preference\n')
            with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            target=home/'.codex/AGENTS.md';managed=target.read_bytes();target.write_bytes(managed+b'Owner edit\n')
            with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'rollback')
            self.assertIn(b'Owner edit',target.read_bytes())
            target.write_bytes(managed);rollout.mutate(root,plan['id'],'rollback')
            self.assertEqual(capture(home),before)

    def test_dynamic_numbered_profiles_and_shared_scope_are_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            plan=rollout.stage(root,home,['codex'],environ={})
            self.assertEqual([p['id'] for p in plan['profiles']],['codex'])
            instruction=next(r for r in plan['entries'] if r['role']=='instruction')
            self.assertEqual(set(instruction['profiles']),{'codex','orca-slot-1'})
            self.assertEqual(len([r for r in plan['entries'] if r['role']=='instruction']),1)
            self.assertIn('not only selected profiles',plan['shared_scope'])
            all_profiles=rollout.stage(root,home,environ={})
            self.assertIn('codex-acc-27',[p['id'] for p in all_profiles['profiles']])

    def test_alias_changes_and_skill_collision_refuse(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={})
            alias=next(r for r in plan['entries'] if r['role']=='instruction' and len(r['aliases'])>1)['aliases'][-1]
            path=Path(alias);path.unlink();path.symlink_to(home/'.codex-acc-2/AGENTS.md')
            with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            collision=home/'.config/opencode/skills/ai-env-pr/SKILL.md';collision.parent.mkdir(parents=True);collision.write_text('Existing owner skill')
            with self.assertRaises(ValueError):rollout.stage(root,home,environ={})

    def test_backup_tampering_blocks_rollback_and_legacy_paths_are_guarded(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            for operation in (adapters.apply,adapters.rollback):
                with self.assertRaises(ValueError):operation(root,home)
            folder=rollout.folder_for(root,plan['id']);backup=next(folder.glob('*.before'));backup.write_bytes(b'tampered')
            with self.assertRaises(ValueError):rollout.mutate(root,plan['id'],'rollback')

    def test_existing_unmanaged_shared_skill_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp)
            path=home/'.agents/skills/ai-env-pr/SKILL.md';path.parent.mkdir(parents=True);path.write_text('Owner existing skill')
            with self.assertRaises(ValueError):rollout.stage(root,home,environ={})
            self.assertEqual(path.read_text(),'Owner existing skill')

    def test_interrupted_rollback_can_resume_without_losing_preimages(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);before=capture(home);plan=rollout.stage(root,home,environ={})
            rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            atomic=adapters.atomic;failed=[False]
            def interrupt(path,data,mode=0o600):
                if path.is_relative_to(home) and path.name in ('AGENTS.md','CLAUDE.md') and not failed[0]:
                    failed[0]=True;raise OSError('synthetic rollback interruption')
                return atomic(path,data,mode)
            with patch.object(adapters,'atomic',side_effect=interrupt):
                with self.assertRaises(OSError):rollout.mutate(root,plan['id'],'rollback')
            self.assertEqual(rollout.inspect(root,plan['id'])['phase'],'rolling_back')
            rollout.mutate(root,plan['id'],'rollback')
            self.assertEqual(capture(home),before)

    def test_native_status_and_legacy_mutations_do_not_conflict(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            with patch.object(environment,'ROOT',root),patch.object(Path,'home',return_value=home),patch.object(sys,'argv',['ai-env','verify']),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(environment.main(),0)
            with patch.object(environment,'ROOT',root),patch.object(Path,'home',return_value=home),patch.object(sys,'argv',['ai-env','sync']),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(environment.main(),2)

    def test_update_needs_new_plan_and_original_rollback_first(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=fixture(temp);plan=rollout.stage(root,home,environ={});rollout.mutate(root,plan['id'],'apply',approve=plan['id'])
            source=root/'personal/confirmed.md';source.write_text(source.read_text().replace('P03 — Keep','P03 — Always keep'))
            new=rollout.stage(root,home,environ={});self.assertNotEqual(new['id'],plan['id'])
            with self.assertRaises(ValueError):rollout.mutate(root,new['id'],'apply',approve=new['id'])
            rollout.mutate(root,plan['id'],'rollback')
            fresh=rollout.stage(root,home,environ={});rollout.mutate(root,fresh['id'],'apply',approve=fresh['id'])
            self.assertIn(b'Always keep',(home/'.codex/AGENTS.md').read_bytes())


if __name__=='__main__':unittest.main(verbosity=2)
