#!/usr/bin/env python3
"""Consistency tests on synthetic homes only; no agent or service calls."""
import copy
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'bin'))
import environment as env
import environment_scan as scan
import adapters


def fixture(temp):
    root, home = Path(temp).resolve()/'canonical', Path(temp).resolve()/'home'
    (root/'adapters/private').mkdir(parents=True)
    manifest = env.load_manifest(ROOT)
    (root/'capabilities.json').write_text(json.dumps(manifest))
    for section in ('shared_context','workflows','verification'):
        for row in manifest[section]:
            if 'path' in row:
                p=root/row['path']; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('Synthetic canonical context\n')
    for relative in adapters.TARGETS.values():
        p=home/relative; p.parent.mkdir(parents=True,exist_ok=True); p.write_text('Existing scoped guidance\n'); p.chmod(0o640)
    for relative in ('.claude-acc-1', '.codex', '.codex-acc-3'):
        (home/relative).mkdir()
    return root,home,manifest


class Consistency(unittest.TestCase):
    def test_jsonc_preserves_url_and_comma_in_string(self):
        value=scan.jsonc('{/*comment*/"url":"https://example.invalid/", "text":",}", "quote":"a\\\"b", "values":[1, // trailing\n],}')
        self.assertEqual(value['text'],',}')
        self.assertEqual(value['quote'],'a"b')
        self.assertEqual(value['values'],[1])

    def test_metadata_omits_sensitive_values_and_does_not_execute(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            marker=home/'NEVER_EXECUTE'
            secret='SYNTHETIC_PRIVATE_VALUE'
            p=home/'.claude/settings.json'
            p.write_text(json.dumps(dict(model=secret, env={'API_KEY':secret},
                 hooks={'Stop':[{'hooks':[{'type':'command','command':'touch '+str(marker)}]}]},
                 mcpServers={'private-server':{'command':'node','args':[secret], 'env':{'TOKEN':secret}, 'url':'https://private.invalid/'+secret}},
                 permissions={'allow':['Bash('+secret+')']})))
            summary=scan.config(p,{})
            serialized=json.dumps(summary)
            for forbidden in (secret,'private.invalid','private-server',str(marker),'API_KEY','TOKEN'):
                self.assertNotIn(forbidden,serialized)
            self.assertEqual(summary['hooks']['handlers'],1)
            self.assertFalse(marker.exists())

    def test_identity_changes_do_not_create_capability_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            a=home/'.codex/config.toml'; b=home/'.codex-acc-3/config.toml'
            a.write_text('model="model-a"\nmodel_provider="account-a"\n')
            b.write_text('model="model-b"\nmodel_provider="account-b"\n')
            x=scan.config(a,{}); y=scan.config(b,{})
            self.assertNotEqual(x['sha256'],y['sha256'])
            for key in ('mcp','hooks','plugins','policy','context'):
                self.assertEqual(x[key],y[key])

    def test_sync_dry_run_idempotence_scope_and_rollback(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            account_config=home/'.codex-acc-2/config.toml'
            account_config.write_text('model="synthetic"\n[model_providers.private]\nbase_url="https://example.invalid"\n')
            before=account_config.read_bytes()
            snapshot=env.collect(root,home,manifest,{'PATH':''})
            plan=env.sync(root,home,manifest,snapshot,True)
            self.assertEqual(plan['primary']['files_to_change'],3)
            self.assertFalse((root/'adapters/private/staged').exists())
            self.assertFalse((root/'adapters/private/active.json').exists())
            result=env.sync(root,home,manifest,snapshot)
            self.assertEqual(result['primary']['files_changed'],3)
            self.assertFalse((home/'.claude-acc-1/CLAUDE.md').exists())
            self.assertFalse((home/'.codex/AGENTS.md').exists())
            after=env.collect(root,home,manifest,{'PATH':''})
            self.assertTrue(after['primary']['valid'])
            repeat=env.sync(root,home,manifest,after)
            self.assertEqual(repeat['primary']['files_changed'],0)
            self.assertEqual(repeat['staged_previews_changed'],0)
            self.assertEqual(account_config.read_bytes(),before)
            adapters.rollback(root,home)
            rolled=env.collect(root,home,manifest,{'PATH':''})
            self.assertTrue(rolled['primary']['valid'])
            self.assertEqual(env.sync(root,home,manifest,rolled)['primary']['files_changed'],3)

    def test_missing_required_tool_fails_doctor(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            adapters.apply(root,home)
            result=env.doctor(env.collect(root,home,manifest,{'PATH':''}))
            self.assertFalse(result['passed'])
            self.assertIn('CLI absent from current PATH: git',result['errors'])

    def test_no_rollout_expansion_through_manifest_or_journal(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            changed=copy.deepcopy(manifest);changed['approved_primary_profiles']['codex']='codex'
            (root/'capabilities.json').write_text(json.dumps(changed))
            with self.assertRaises(ValueError):env.load_manifest(root)
            adapters.apply(root,home)
            state=env.active(root)
            state['entries'][0]['target']=str(home/'.codex/AGENTS.md')
            adapters.save(root/'adapters/private/active.json',state)
            with self.assertRaises(ValueError):env.expectations(root,home)

    def test_external_edits_refuse_sync_without_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp);adapters.apply(root,home)
            path=home/adapters.TARGETS['claude'];path.write_bytes(path.read_bytes()+b'Owner addition\n')
            original=path.read_bytes()
            snapshot=env.collect(root,home,manifest,{'PATH':''})
            self.assertFalse(snapshot['primary']['valid'])
            with self.assertRaises(ValueError):env.sync(root,home,manifest,snapshot)
            self.assertEqual(original,path.read_bytes())

    def test_symlink_aliases_are_grouped_and_not_activated(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            default=home/'.codex/AGENTS.md';default.write_text('Existing shared instructions')
            slot=home/'Library/Application Support/orca/codex-accounts/opaque/home'
            slot.mkdir(parents=True);(slot/'AGENTS.md').symlink_to(default)
            snapshot=env.collect(root,home,manifest,{'PATH':''})
            self.assertTrue(any(set(g['profiles'])=={'codex','orca-slot-1'} for g in snapshot['instruction_alias_groups']))
            env.sync(root,home,manifest,snapshot)
            self.assertNotIn(adapters.BEGIN,default.read_bytes())

    def test_new_numbered_and_override_namespaces(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            (home/'.codex-acc-27').mkdir()
            override=home/'other-claude';override.mkdir()
            rows=scan.discover(home,{'CLAUDE_CONFIG_DIR':str(override)})
            self.assertTrue(any(label=='codex-acc-27' for _,label,_ in rows))
            self.assertTrue(any(label=='override-claude_config_dir' for _,label,_ in rows))

    def test_codex_hook_state_is_not_a_handler(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'config.toml'
            path.write_text('[hooks]\nstate="enabled"\n')
            self.assertEqual(scan.config(path,{})['hooks']['handlers'],0)

    def test_catalog_detects_missing_mcp_without_enabling_service(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home,manifest=fixture(temp)
            manifest['mcp_definitions']['catalog']=[dict(id='M-synthetic',variants=[dict(profiles=['codex-acc-2'],transport='stdio',executable='node',configured_enabled=True)])]
            snapshot=env.collect(root,home,manifest,{'PATH':''})
            finding=next(f for f in snapshot['findings'] if f['dimension']=='MCP catalog baseline')
            self.assertEqual(finding['missing_metadata_definitions'],1)
            env.sync(root,home,manifest,snapshot)
            self.assertFalse((home/'.codex-acc-2/config.toml').exists())

if __name__=='__main__':unittest.main(verbosity=2)
