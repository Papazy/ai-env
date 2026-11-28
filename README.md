# Personal AI engineering foundation v1

This directory holds a concise context bootstrap, seven owner-confirmed operating goals, six confirmed personalization preferences, and five on-demand workflows. Agent-native instructions remain the entry points. Detailed project and historical material is opt-in and local.

The Git repository contains reusable source files and the empty handoff template. Local project registries, task records, recovery journals, backups, source references and pending preference review material are excluded. A fresh clone has no profile activation state and no project registry; context discovery treats a missing registry as no project mappings. Cloning does not activate adapters. Preserve the original local backups separately if rollback is needed on an existing installation.

## Daily use

Start your task in its normal repository with the selected agent. The adapter asks the agent to read AGENTS.md here and personal/confirmed.md. Ask for PR preparation, verification evidence, a handoff or a preference proposal naturally; the bootstrap indexes the corresponding workflow.

A deterministic discovery helper is available as python3 ~/ai-env/bin/context.py --project <workspace>. It returns a short context path list. It does not load a project's records unless the exact workspace or a child of a registered workspace is explicitly selected. The empty projects/registry.json can later hold reviewed workspace/context mappings. Registry entries use workspace and context fields; context paths are relative to projects/.

## Activation and rollback

Current state: [daily-use native activation](docs/daily_use_activation.md) is approved and active across 13 namespaces. Generated native defaults and seven self-contained on-demand skills replace pointer-only adapters, with zero permission/MCP changes. Readback and idempotent reapply passed. Fresh Claude1/OpenCode tests demonstrated native ai-env-pr loading without external canonical reads or permission denial; broader workflow/runtime parity remains unverified. Use ai-env rollout with the approved plan ID for recovery. The legacy-pilot commands below apply only after the native transaction is rolled back.

The initial primary profiles are Codex account-2, default Claude Code, and default OpenCode. Codex default, Orca runtime and four Orca-managed slots share one instruction file: six namespaces in total. Selecting account-2 for the pilot avoids changing that shared target. No account is switched by applying an adapter.

Run python3 ~/ai-env/bin/adapters.py apply --dry-run to inspect the primary-profile plan, then use apply to append missing adapters. A second apply is a no-op. Start a fresh agent session after activation. Claude uses its native file import. Codex and OpenCode use a concise read instruction in their existing global instruction files.

Run python3 ~/ai-env/bin/adapters.py rollback --dry-run and then rollback to restore the three original instruction files. Backups and a recovery journal are kept under adapters/. Rollback refuses external edits so it cannot silently discard subsequent owner changes. Retain this directory until rollback has completed.

Apply changes only the three instruction files in the approved primary target map. It does not edit model settings, providers, account routes or permissions. Other profile mappings are staged in adapters/private/profile-plan.json. Antigravity activation is deferred.

## Evidence and privacy

Personal defaults are owner-approved only when an approval reference is recorded. Candidate instruction and memory conventions are indexed in adapters/private/review.jsonl with source references, confidence and pending status. Project-memory bodies are not copied into global context.

Task records and project registries are excluded from version control; only the empty handoff template is tracked. Explicit retrieval limits default injection; this is not an access-control sandbox against an agent already authorized to read the home directory. Use the host's existing permissions and the current task's privacy scope.

Run python3 -B -m unittest discover -s ~/ai-env/tests -p 'test_*.py' for the deterministic suite. Runtime procedures are described in tests/runtime-smoke.md. The three owner-approved pilot launches are complete; additional calls require a new approval. File-level checks do not establish native runtime behavior.

## Capability consistency

capabilities.json declares the shared capability contract, identity exclusions and agent/profile exceptions. It does not contain credentials or activate MCP services. Existing native skills are inventoried; none has been approved for automatic registration across agents yet.

Use ~/ai-env/bin/ai-env status, doctor, diff, sync --dry-run, sync, verify, or rollback --dry-run. Rollback without --dry-run restores the three pilot instruction files. Read-only commands do not write snapshots unless --record is passed; sync --dry-run writes nothing. Commands use the current host PATH for discovery and never execute profile wrappers, hooks, agents or MCP servers.

sync keeps the approved three primary adapters consistent and writes inert previews for other supported namespaces under adapters/private/staged/. It cannot activate additional profiles, copy authentication, synchronize native permissions/hooks/plugins, install tools or change model routes. Additional profile rollout remains a separate owner-approved step after runtime validation. A shared instruction file can affect several namespaces; previews do not imply independently writable targets.

verify checks required canonical files, executable presence and managed transaction integrity. Passing means deterministic configuration checks passed, with warnings retained. It does not certify model behavior, tool authorization, MCP connectivity or equivalent skills. Rollback can recover the approved pilot instructions even if the manifest or an unrelated profile is broken; unexpected target changes still require review.

## Current activation evidence

Codex account-2 previously completed a synthetic PR/check/handoff task. After the owner restored 9router, selected claude1 and approved native activation, fresh Claude1/OpenCode sessions loaded the exact generated ai-env-pr body using only native skill tools. Neither needed a tool read of the canonical directory or a permission change. Both reflected language, commit and PR defaults; OpenCode did not demonstrate proportional-investigation comprehension in its summary. Eight explicitly approved launches are now exhausted. Other workflow execution, paired global-preference reload and all-account runtime parity remain unproven. See [runtime validation](docs/runtime_validation.md).

Read [daily-use activation](docs/daily_use_activation.md) for current configuration state and [runtime_validation](docs/runtime_validation.md) for earlier runtime evidence and limits. The owner subsequently resolved the four personalization decisions and confirmed six preferences; see [confirmed personalization](docs/confirmed_personalization_update.md). Universal writing, PR and UI guidance are now embedded in generated native skills on demand. The canonical detailed UI application checklist remains proposed. Historical project knowledge stays private and unapproved; the local personal/review/owner_review.md records the resolution without promoting the 737 lexical candidates.

python3 ~/ai-env/bin/prepare_capabilities.py renders inert native skill/MCP snippets. python3 ~/ai-env/bin/prepare_rollout.py prepares exact before/after instruction files grouped by physical target. Both write ignored staging only, never profiles, and have no activation mode. Broader activation and native capability selection remain separate owner decisions. See [capability proposal](docs/shared_capability_proposal.md) and [rollout plan](docs/profile_rollout_plan.md).

Use ~/ai-env/bin/ai-env rollout plan for the current generated-native changeset. Its apply and rollback subcommands operate only on an exact approved plan ID. Older prepare_rollout.py artifacts remain available for provenance but are superseded by this native plan. prepare_capabilities.py now stages the seven self-contained skills from canonical sources, rather than the old reference-only aliases. Private artifacts are never generator inputs.
