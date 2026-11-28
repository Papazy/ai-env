# Foundation activation summary

The foundation now has observed daily-use evidence on Codex account-2 for a small synthetic PR/verification/handoff task. Consistency across all three agents is not achieved: Claude default needs owner authentication, and OpenCode's existing loopback provider endpoint was unavailable. No account or route was changed to hide these failures.

## Implemented corrections

| Finding | Correction and proof |
|---|---|
| Management rollback loaded the manifest and scanned unrelated profiles before recovery | Recovery now uses only the existing transaction, fixed target scope and verified backups; regression test restores originals with a malformed manifest and a forbidden scanner |
| Direct adapter CLI failed on a fresh clone without private state directories | Explicit apply creates its private state; no-transaction rollback remains a no-op |
| Direct adapter journal paths were less constrained than the management wrapper | One shared validator checks the three approved targets, transaction identity and backup locations before apply/rollback |
| Changed file permissions could be silently overwritten during recovery | Apply/rollback refuse externally changed modes; original permissions are not relaxed |
| Project registry accepted empty/relative workspaces, duplicate mappings and string context fields | Inputs now reject ambiguous or malformed scope |
| Handoff shape accepted blank criteria or malformed check objects | Explicit validation errors added |
| Explicit status recording assumed a private directory already existed | Record mode creates only its requested private output directory |
| Public manifest contained observed machine/profile MCP metadata | Observations moved to ignored local catalog; the public manifest retains only the capability contract and private-file reference |
| README described four shared Orca namespaces while newer evidence showed six total aliases | Daily-use and rollout documentation now identifies default Codex plus Orca runtime and four slots |
| Metadata CLI claimed runtime had never run / approval was pending | It now separates its own file check from runtime certification and directs readers to evidence |

No native instruction block or approved pilot write target was changed. The existing backups and active recovery transaction remain valid. All 193 protected configuration/instruction/memory files matched their start-of-phase hashes after the runtime attempts. Prior historical research remains preserved.

## Deliverables and current gates

- runtime_validation.md: three launches, native usage, observed Codex behavior, two access blockers and untested cases.
- personalization_consolidation.md: 737 labels reduced to 346 distinct lines; four pending owner decisions, without promoting project memory globally.
- shared_capability_proposal.md: reuse native tools; optional thin skill aliases and Context7 snippets staged only.
- profile_rollout_plan.md: exact additional instruction changes for five physical targets affecting ten namespaces; approval pending.

The deterministic suite is 33 tests: nine foundation, eleven consistency and thirteen activation/regression tests. Final validation also checks live readback, no-op sync, rollback preview, source preservation, staging idempotence and tracked-file hygiene. These checks are separate from the three quota-consuming runtime attempts.

The skill creator's bundled validator failed to import its PyYAML dependency; no packages were installed. The minimal staged formats passed standard-library checks. Cross-agent native skill execution and MCP connectivity remain unverified.

## Usable next step

Use the existing Codex account-2 profile in the intended repository. Its pilot adapter points to the canonical seven goals and five workflows. Ask naturally for PR preparation, appropriate verification or a handoff; the observed fixture demonstrates that those procedures can be found and used without pasting them into the task prompt. This is one observed task, not evidence of universal reliability or model superiority.

The owner must resolve Claude login and the existing OpenCode endpoint before further approved runtime attempts. For personalization, review personal/review/owner_review.md: four decisions, not hundreds of excerpts. Separately choose whether native skill aliases or optional MCP add value, then approve the concrete broader instruction changeset after primary validation.

Private evidence references AV-R1/R2, AV-P1/P2, AV-C1/C2, AV-L1 and AV-T1 resolve locally. Share these sanitized reports; keep source excerpts, native raw logs, local paths, registry mappings, backups and recovery journals local.
