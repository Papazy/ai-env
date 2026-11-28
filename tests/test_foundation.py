#!/usr/bin/env python3
"""Synthetic deterministic tests; never invoke an AI agent or touch employer repositories."""
import importlib.util,json,subprocess,tempfile,unittest,hashlib,os,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
ad=module('adapters_test',ROOT/'bin/adapters.py')
context=module('context_test',ROOT/'bin/context.py')
pr=module('pr_test',ROOT/'bin/pr-context.py')
def setup_fixture(base):
    root=base/'canonical';home=base/'home'
    (root/'adapters/private').mkdir(parents=True)
    for relative in ad.TARGETS.values():
        p=home/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('Original guidance\n');p.chmod(0o640)
    return root,home
class Foundation(unittest.TestCase):
    def test_apply_twice_rollback_bytes_and_mode(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=setup_fixture(Path(temp).resolve())
            before={k:(home/v).read_bytes() for k,v in ad.TARGETS.items()}
            self.assertEqual(ad.apply(root,home,True)['files_to_change'],3)
            self.assertFalse((root/'adapters/private/active.json').exists())
            self.assertEqual(ad.apply(root,home)['files_changed'],3)
            self.assertEqual(ad.apply(root,home)['files_changed'],0)
            for p in ad.TARGETS.values():self.assertEqual((home/p).read_bytes().count(ad.BEGIN),1)
            self.assertEqual(ad.rollback(root,home,True)['files_to_change'],3)
            ad.rollback(root,home)
            self.assertEqual(ad.rollback(root,home)['files_changed'],0)
            for k,p in ad.TARGETS.items():
                self.assertEqual((home/p).read_bytes(),before[k]);self.assertEqual((home/p).stat().st_mode&0o777,0o640)
    def test_preflight_prevents_partial_apply(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=setup_fixture(Path(temp).resolve());p=home/ad.TARGETS['opencode'];p.unlink();p.symlink_to(home/ad.TARGETS['claude'])
            with self.assertRaises(ValueError):ad.apply(root,home)
            self.assertNotIn(ad.BEGIN,(home/ad.TARGETS['claude']).read_bytes())
    def test_external_edits_protected_on_rollback(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=setup_fixture(Path(temp).resolve());ad.apply(root,home)
            p=home/ad.TARGETS['claude'];p.write_bytes(p.read_bytes()+b'Owner edit\n')
            other=(home/ad.TARGETS['codex']).read_bytes()
            with self.assertRaises(ValueError):ad.rollback(root,home)
            self.assertEqual(other,(home/ad.TARGETS['codex']).read_bytes())
    def test_partial_apply_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=setup_fixture(Path(temp).resolve());ad.apply(root,home)
            state=json.loads((root/'adapters/private/active.json').read_text());row=state['entries'][1]
            Path(row['target']).write_bytes(Path(row['backup']).read_bytes())
            state['phase']='prepared';ad.save(root/'adapters/private/active.json',state)
            self.assertEqual(ad.apply(root,home)['files_changed'],1)
            ad.rollback(root,home)
    def test_only_registered_project_context_and_no_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp).resolve();(root/'projects').mkdir();(root/'projects/a.md').write_text('Restricted synthetic project A')
            (root/'projects/registry.json').write_text(json.dumps([dict(workspace=str(root/'A'),context=['a.md'])]))
            self.assertEqual(context.project_context(root,root/'B'),[])
            self.assertEqual(context.project_context(root,root/'A/src'),[str(root/'projects/a.md')])
            (root/'projects/registry.json').write_text(json.dumps([dict(workspace=str(root/'A'),context=['../outside.md'])]))
            with self.assertRaises(ValueError):context.project_context(root,root/'A')
    def test_canonical_preference_references_survive_content_change(self):
        with tempfile.TemporaryDirectory() as temp:
            root,home=setup_fixture(Path(temp).resolve());(root/'personal').mkdir()
            pref=root/'personal/confirmed.md';pref.write_text('Synthetic preference one')
            ad.apply(root,home);before={k:(home/v).read_bytes() for k,v in ad.TARGETS.items()}
            pref.write_text('Synthetic preference two')
            self.assertEqual(ad.apply(root,home)['files_changed'],0)
            self.assertEqual(before,{k:(home/v).read_bytes() for k,v in ad.TARGETS.items()})
            self.assertEqual(pref.read_text(),'Synthetic preference two')
    def test_handoff_acceptance_and_check_states(self):
        row=json.loads((ROOT/'tasks/handoff-template.json').read_text())
        row.update(objective='Synthetic objective',workspace='/synthetic',current_state='Investigated',acceptance_criteria=['The synthetic marker is returned'])
        row['verification']=[dict(execution='skipped',result='unknown',reason='fixture only')]
        self.assertTrue(context.validate_handoff(row))
        saved=json.loads(json.dumps(row));self.assertEqual(saved['acceptance_criteria'],row['acceptance_criteria'])
        saved['verification'][0]['result']='passed'
        with self.assertRaises(ValueError):context.validate_handoff(saved)
        row['acceptance_criteria']=[]
        with self.assertRaises(ValueError):context.validate_handoff(row)
    def test_real_git_diff_and_relevant_repo_standard(self):
        with tempfile.TemporaryDirectory() as temp:
            repo=Path(temp).resolve()
            def git(*args):
                return subprocess.run(['git','-c','core.hooksPath=/dev/null','-c','commit.gpgsign=false','-c','user.name=Foundation Fixture','-c','user.email=fixture@example.invalid','-C',str(repo),*args],check=True,capture_output=True,text=True).stdout
            git('-c','init.templateDir=','init','-q')
            (repo/'.github').mkdir();(repo/'src').mkdir()
            (repo/'AGENTS.md').write_text('Use the repository PR template.')
            (repo/'.github/pull_request_template.md').write_text('Fixture change\nFixture verification\n')
            (repo/'src/AGENTS.md').write_text('Scoped synthetic constraint')
            (repo/'src/value.txt').write_text('before\n')
            git('add','.');git('commit','-qm','fixture')
            base=git('rev-parse','HEAD').strip()
            (repo/'src/value.txt').write_text('after\n')
            (repo/'untracked.txt').write_text('untracked fixture')
            result=pr.gather(repo,base)
            self.assertIn('+after',result['working_diff'])
            self.assertIn(str(repo/'.github/pull_request_template.md'),result['conventions_to_read'])
            self.assertIn(str(repo/'src/AGENTS.md'),result['conventions_to_read'])
            self.assertIn('untracked.txt',result['untracked'])
    def test_bootstrap_has_no_automatic_restricted_paths(self):
        text=(ROOT/'AGENTS.md').read_text()
        self.assertLess(len(text.encode()),2048)
        self.assertNotIn('review.jsonl',text)
        self.assertNotIn('review-sources.json',text)
        self.assertEqual(len(list((ROOT/'workflows').glob('*.md'))),5)
        self.assertIn('repository instructions',text)
        self.assertEqual(json.loads((ROOT/'personal/proposal-template.json').read_text())['approval_status'],'pending')
if __name__=='__main__':unittest.main(verbosity=2)
