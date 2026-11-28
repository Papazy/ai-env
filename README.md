# Personal AI engineering foundation v1

This directory holds a concise context bootstrap, seven owner-confirmed operating goals, and five on-demand workflows. Agent-native instructions remain the entry points. Detailed project and historical material is opt-in and local.

The Git repository contains reusable source files and the empty handoff template. Local project registries, task records, recovery journals, backups, source references and pending preference review material are excluded. A fresh clone has no profile activation state and no project registry; context discovery treats a missing registry as no project mappings. Cloning does not activate adapters. Preserve the original local backups separately if rollback is needed on an existing installation.

## Daily use

Start your task in its normal repository with the selected agent. The adapter asks the agent to read AGENTS.md here and personal/confirmed.md. Ask for PR preparation, verification evidence, a handoff or a preference proposal naturally; the bootstrap indexes the corresponding workflow.

A deterministic discovery helper is available as python3 ~/ai-env/bin/context.py --project <workspace>. It returns a short context path list. It does not load a project's records unless the exact workspace or a child of a registered workspace is explicitly selected. The empty projects/registry.json can later hold reviewed workspace/context mappings. Registry entries use workspace and context fields; context paths are relative to projects/.

## Activation and rollback

The initial primary profiles are Codex account-2, default Claude Code, and default OpenCode. The default Codex file is shared through four Orca namespaces, so it is staged for later rollout. Selecting account-2 for the pilot avoids changing those shared namespaces. No account is switched by applying an adapter.

Run python3 ~/ai-env/bin/adapters.py apply --dry-run to inspect the primary-profile plan, then use apply to append missing adapters. A second apply is a no-op. Start a fresh agent session after activation. Claude uses its native file import. Codex and OpenCode use a concise read instruction in their existing global instruction files.

Run python3 ~/ai-env/bin/adapters.py rollback --dry-run and then rollback to restore the three original instruction files. Backups and a recovery journal are kept under adapters/. Rollback refuses external edits so it cannot silently discard subsequent owner changes. Retain this directory until rollback has completed.

Apply changes only the three instruction files in the approved primary target map. It does not edit model settings, providers, account routes or permissions. Other profile mappings are staged in adapters/private/profile-plan.json. Antigravity activation is deferred.

## Evidence and privacy

Personal defaults are owner-approved only when an approval reference is recorded. Candidate instruction and memory conventions are indexed in adapters/private/review.jsonl with source references, confidence and pending status. Project-memory bodies are not copied into global context.

The tasks/ and projects/ directories are excluded from version-control proposals by default. Their permissions and explicit retrieval prevent accidental default injection; this is not an access-control sandbox against an agent already authorized to read the home directory. Use the host's existing permissions and the current task's privacy scope.

Run python3 ~/ai-env/tests/test_foundation.py for synthetic deterministic checks. Agent runtime tests are described in tests/runtime-smoke.md and require owner approval for model/quota use. File-level validation does not establish that every agent follows the bootstrap at runtime.

## Capability consistency

capabilities.json declares the shared capability contract, identity exclusions and agent/profile exceptions. It does not contain credentials or activate MCP services. Existing native skills are inventoried; none has been approved for automatic registration across agents yet.

Use ~/ai-env/bin/ai-env status, doctor, diff, sync --dry-run, sync, verify, or rollback --dry-run. Rollback without --dry-run restores the three pilot instruction files. Read-only commands do not write snapshots unless --record is passed; sync --dry-run writes nothing. Commands use the current host PATH for discovery and never execute profile wrappers, hooks, agents or MCP servers.

sync keeps the approved three primary adapters consistent and writes inert previews for other supported namespaces under adapters/private/staged/. It cannot activate additional profiles, copy authentication, synchronize native permissions/hooks/plugins, install tools or change model routes. Additional profile rollout remains a separate owner-approved step after runtime validation. A shared instruction file can affect several namespaces; previews do not imply independently writable targets.

verify checks required canonical files, executable presence and managed transaction integrity. Passing means deterministic configuration checks passed, with warnings retained. It does not certify model behavior, tool authorization, MCP connectivity or equivalent skills. Run python3 ~/ai-env/tests/test_environment.py for the synthetic consistency tests. Detailed sanitized findings and limitations are in the research environment-audit/export reports.
