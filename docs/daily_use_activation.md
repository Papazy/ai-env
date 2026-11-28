# Daily-use native activation

The owner explicitly approved the exact plan below on 28 November 2026. All 36 managed entries are active across 13 namespaces. Readback, backup integrity, a no-op reapply and rollback preview passed. Separately approved fresh tests now demonstrate native preference availability and exact ai-env-pr body loading on Claude1 and OpenCode, without canonical-directory reads or permission denials. Whole-workflow and all-profile runtime parity are not established.

## Native interactive loading evaluated first

The retained Claude1 trace shows native instruction discovery followed by denied tool reads of the canonical preferences and workflow. OpenCode's corrected-directory trace shows the same distinction: repository checks passed, external canonical-directory reads were auto-rejected. These are permission-boundary observations, not evidence that user-level native instructions cannot load.

The installed Claude help supports interactive operation and native skills; OpenCode 1.18.34 exposes an interactive run option. In an owner-attended session, use the normal selected profile in the intended repository, confirm the repository root, then review a specific file/skill permission prompt. OpenCode documents once, always for the current session, and reject. Prefer the single-operation option for diagnosis. Do not use auto-approval, a bypass mode, a blanket external-directory allow rule or an added directory covering the whole ai-env tree.

This option was evaluated from installed help, retained failures and official documentation, not by an unapproved model call. Its remaining limitation is repeated external reads and permission prompts when the current adapter only points at the canonical tree. Native interactive approval has not yet been exercised; the six earlier launch approvals are exhausted.

## Proposed native output

Generate a 3,261-byte native global block containing all seven confirmed goals, six confirmed preferences and an on-demand skill index. It does not import or ask the agent to read the canonical tree. Existing unrelated native instructions remain intact; only the tracked legacy ai-env adapter block is replaced. Detailed PR, writing and UI standards remain in native skills rather than always-loaded context.

Generate seven self-contained native skills from twelve explicitly allowlisted canonical files. Total skill-body output is 15,849 bytes, loaded on demand; file sizes are not token estimates. Canonical standards are embedded without semantic rewriting. Only workflow passages requiring canonical helper/file reads receive narrow, checked native equivalents. If the source wording changes, generation stops for review instead of silently dropping guidance.

| Native skill | Included capability |
|---|---|
| ai-env-context | Scoped repository discovery; no automatic global registry or memory traversal |
| ai-env-pr | Actual Git diff and repository conventions; full confirmed PR/writing standards |
| ai-env-verify | Appropriate evidence, execution/result distinctions and verification levels |
| ai-env-handoff | Exact acceptance criteria, failed approaches and embedded empty record shape |
| ai-env-preference | Pending proposals with embedded shape; explicit approval remains required |
| ai-env-writing | Confirmed universal writing and language standard |
| ai-env-ui | Confirmed visual priorities and clearly proposed application guidance |

Generated handoff/proposal records belong to an explicitly selected project/local location, not a global automatically loaded task store. Private memory, review queues, backups, research evidence, credentials, project registry and project-specific content are not generator inputs. The canonical source remains authoritative; edits to generated outputs are treated as conflicts, not automatically overwritten.

## Approved and applied writes

Plan ID: `16146cc6ad7f1d45667ea2aa4a068cf45ac18f01a8047c42afeda2df6d8dca1a`.

| Physical instruction file | Action | Affected namespace(s) |
|---|---|---|
| ~/.claude/CLAUDE.md | Replace existing ai-env block; preserve original content/mode | Claude default |
| ~/.claude-acc-1/CLAUDE.md | Create with mode 0600 | claude1 / account-1 |
| ~/.claude-acc-2/CLAUDE.md | Append generated block; preserve original content/mode | Claude account-2 |
| ~/.codex/AGENTS.md | Append one generated block | Codex default, Orca runtime and four managed slots; six namespace aliases |
| ~/.codex-acc-2/AGENTS.md | Replace existing ai-env block | Codex account-2 |
| ~/.codex-acc-3/AGENTS.md | Append generated block | Codex account-3 |
| ~/.codex-acc-4/AGENTS.md | Append generated block | Codex account-4 |
| ~/.config/opencode/AGENTS.md | Replace existing ai-env block | OpenCode default |

Also create seven SKILL.md files at ~/.agents/skills/ai-env-{context,pr,verify,handoff,preference,writing,ui}/SKILL.md and 21 directory symlinks, one per skill in each of ~/.claude/skills, ~/.claude-acc-1/skills and ~/.claude-acc-2/skills. There is only one physical skill set. No second OpenCode copy or per-Codex-account copy is installed. The three Claude directories provide native discovery aliases, not independent editable skill sources.

Total: 36 managed entries (8 instruction files, 7 skill files, 21 symlinks), with 8 missing parent directories created as 0700. Seven existing files preserve their modes; new regular files use 0600. Existing Codex/Orca instruction symlinks stay unchanged. Thirteen discovered namespaces are selected; Antigravity remains deferred. Shared HOME skill discovery can also expose the set to other compatible local agents; this broader discovery scope is part of the approval, not an account-specific guarantee.

OpenCode can scan shared skills and the default-Claude alias location. Both resolve to the same physical files with identical names/content. Native catalog deduplication on this installed version is unverified and must be inspected in the focused runtime test; do not certify parity from the symlinks alone. Existing conflicting ai-env skill definitions cause staging refusal rather than replacement.

The complete private approval artifact contains exact absolute paths, preimages, modes, payload/source/implementation hashes, affected aliases and recovery locations. It is under adapters/private/native-rollout/<plan-id>/plan.json; local owner_review.md records the reviewed scope and owner-approval.json records direct approval. Changing source files, implementation, selected profiles or target state requires a new exact plan and approval.

## Permission and account changes

**Persistent permission changes: none. MCP configuration changes: none.** Authentication, credentials, account routes, model selection, subscriptions, usage limits, session state, hooks, plugins and unrelated instructions are outside the write set. No external service is enabled or contacted by rollout.

Native instruction/skill discovery is distinct from tool execution. Self-contained native context removes the known need for external canonical-file reads, but native skill selection or a repository command can still ask for permission or be denied. Any owner interaction during a future test is specific to the displayed native operation; it is not approval to persist broader allow rules.

## Management and recovery

The existing entry point now supports:

    ~/ai-env/bin/ai-env rollout plan
    ~/ai-env/bin/ai-env rollout plan --profiles claude-acc-1 opencode
    ~/ai-env/bin/ai-env rollout verify --plan <exact-id>
    ~/ai-env/bin/ai-env rollout apply --plan <exact-id> --approve <exact-id> --dry-run
    ~/ai-env/bin/ai-env rollout apply --plan <exact-id> --approve <exact-id>
    ~/ai-env/bin/ai-env rollout rollback --plan <exact-id> --dry-run
    ~/ai-env/bin/ai-env rollout rollback --plan <exact-id>

Discovery proposes target candidates; it never authorizes writing them. Apply accepts only an explicitly approved, hash-bound plan with before/after payloads. A second apply is a no-op. All preimages and current targets are checked before the first write, and the recovery journal is persisted before mutation. Changed aliases, file contents, permissions, payloads or backups cause refusal. Incomplete application can resume with the same approval or roll back. No unknown wrapper or agent is executed.

Rollback restores original bytes/modes and removes only newly managed files/symlinks whose current state matches the plan. It removes empty directories created by the transaction and retains owner-added contents. It does not require current canonical documents to match the old generation. Original pilot transaction data remain intact; legacy adapter mutations are refused while a native transaction is active. Roll back the native transaction first to return to the exact previous pilot state.

After a canonical update, stage and review a new generation. This minimal version permits one active native transaction: roll it back, then stage/approve the replacement from restored preimages. It deliberately refuses overlapping transactions instead of building a version-stack manager. The code supports discovered numbered/custom profile roots, but its approved write set remains explicit and limited to native instruction files and the selected skill set.

## Skills and MCP preparation

prepare_capabilities.py now uses the same self-contained generator. It stages seven native skills and three existing public Context7 format snippets, idempotently, without writing profiles. Old reference-only template files remain as historical scaffolding and are no longer the generator's input. Core file/search/Git/check workflows use existing native tools and CLI commands. Filesystem/Git MCP installation is not required to duplicate those capabilities.

Context7 stays optional and staged. Codex/OpenCode snippets remain disabled; Claude's snippet remains inert outside active configuration. No credentials, endpoint-specific headers or existing authentication state are copied. A future approved integration requires review of its native destination and existing authorization, not replacement of a credential-bearing whole config file. No generic MCP merger or account synchronizer is added.

## Deterministic results and next gate

Fifty-one deterministic tests passed before activation: the preceding 38 plus 13 rollout checks. They cover private canary exclusion, confirmed-standard preservation, repeated generation/apply, physical alias grouping, dynamic profile discovery, exact approval, collisions, changed modes/content, corrupt plan/payload/backup refusal, interrupted apply/rollback recovery and exact rollback on synthetic homes. Approved live apply changed 36 entries. Readback confirms every after-state, seven backup hashes, unchanged physical instruction aliases and all 21 skill symlinks. Reapply changed zero entries; rollback preview covers 36.

The activation approval allowed no model calls. The owner subsequently approved two minimal launches, now completed. Claude1 loaded the skill in 13.826 seconds and OpenCode in 20.112 seconds. Each made exactly one native skill call, with the complete generated body observed in its native event stream; neither used other tools or received a permission denial. No duplicate warning was captured. This verifies the native loading path, not a full catalog audit. See [runtime validation](runtime_validation.md) for native usage and exact limits.

Language, commit fallback and PR structure were reflected in both responses. Claude1 summarized proportional investigation correctly. OpenCode instead described PR inspection steps in that field; comprehension of the intended preference is not demonstrated by this response. No extra call was used to correct it. Workflow execution, other skills/profiles, global-preference reload and scoped-project privacy remain outside this minimal test. A new model allowance is required before further calls; no more calls are needed to record the current evidence.

All 2,509 historical baseline files and five canonical personalization/standard files retain their validated hashes. Of 193 protected file paths, 181 are unchanged and 12 reflect the seven approved existing physical instruction writes plus their five aliases; there are zero unplanned protected changes. The eighth instruction file was previously absent. All provider, permission and MCP configuration files remain unchanged. Native instructions echoed into the current conversation are corroborating configuration evidence, not an independent controlled runtime experiment.

## Compatibility sources and limits

[Claude native memory](https://code.claude.com/docs/en/memory) and [permission documentation](https://code.claude.com/docs/en/permissions) distinguish native loading, external imports and tool requests. [Claude skills](https://code.claude.com/docs/en/skills) documents directory skill aliases. [OpenCode V1 skills](https://opencode.ai/v1/docs/skills/) describes shared-compatible locations; [V1 permissions](https://opencode.ai/v1/docs/permissions/) describes interactive decisions. [Codex skills](https://developers.openai.com/codex/skills/) describes shared user skill discovery. These sources support the selected mechanism, not a claim of installed runtime success. Context7 served 1.18.35 as the closest indexed OpenCode version, not exact 1.18.34. Installed-version runtime validation remains required.
