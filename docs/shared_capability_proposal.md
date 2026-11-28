# Shared capability proposal

The newer [daily-use activation](daily_use_activation.md) supersedes the reference-only skill staging below. The owner approved and activated seven self-contained generated skills, one shared physical skill set and Claude discovery aliases, alongside native defaults across 13 namespaces. Fresh Claude1/OpenCode tests demonstrated exact ai-env-pr native body loading without external canonical-file reads. Other skill/workflow execution remains unverified. MCP snippets remain optional, inactive and outside the rollout write set.

This is a proposed selection, not approval to install, activate, connect or change permissions. Evidence AV-C1 is the preserved skills/configuration inventory; AV-C2 is the current runtime evidence and inert native-format staging plan.

## Minimal useful set

| Class | Capabilities | Current decision |
|---|---|---|
| Required daily capabilities | Native scoped reads/edits/search, Git diff/status, Python helpers, canonical preferences, relevant repository instructions, PR/verification/handoff procedures | Reuse existing native tools and five canonical workflows. No MCP is a universal prerequisite. |
| Optional task-specific tools | gh for authorized PR operations; repository Node/package-manager tooling; Maestro/adb/emulator; browser/simulator checks; build tools | Discover when the task needs them; installation or PATH presence does not prove runtime access. |
| Portable procedural skills | Existing investigate-first and verify-and-stop are useful task-dependent candidates; three thin ai-env PR/verify/handoff aliases are prepared | Do not copy plugin bodies or install duplicates. Choose aliases only if native discovery adds value over the existing bootstrap. Approval pending. |
| Optional MCP | Existing Context7 documentation retrieval | Native snippets prepared, no server activated. Retain profile-local authorization; core Git/file operations already have native equivalents. |
| Agent-specific integrations | Orca CLI, emulator/browser integrations, native hooks, permission systems and plugins | Preserve per-agent behavior; do not blindly replicate configuration. |
| Redundant or overlapping capabilities | Git/filesystem MCP versus native CLI; multiple discovery/review skills; repeated plugin/profile copies | Review task value and scope. Do not remove existing components merely because names overlap. |
| Unverified or incompatible | Legacy per-CODEX_HOME skill discovery, native runtime parity, Antigravity activation, cross-agent hook/permission replication | Defer unverified deployment; blind native-policy replication is incompatible. |

The prior inventory counted 236 skill paths, 228 physical files and 162 content hashes, including cached definitions. Those counts are not a set of 236 enabled capabilities. Six shared global skill definitions were observed; they often depend on Orca. Topic labels are lexical inventory signals, not semantic certification.

## Concrete staged mechanisms

Run python3 ~/ai-env/bin/prepare_capabilities.py to render six inert files under ignored local state: three SKILL.md entry points and three native Context7 snippets. A repeated run changes zero content when the templates are unchanged. The templates are versioned; staged copies, deployment mappings and local observations are private.

The thin skills contain only name/description metadata and a reference to the relevant canonical workflow. They do not duplicate detailed procedures, grant tools or remove scope boundaries. Skills remain unapproved and unregistered.

| Agent | Prepared skill placement option | MCP staging format | Remaining gate |
|---|---|---|---|
| Claude 2.1.328 | Selected config namespace's skills directory | mcpServers object, type http and public URL | Native scope/connection approval; do not edit credential-containing user stores manually |
| Codex 0.172.0 | Shared HOME/.agents/skills, after broader-scope approval | TOML mcp_servers entry, enabled false | Shared placement affects profiles; legacy CODEX_HOME placement is not certified |
| OpenCode 1.18.34 | Global config skills or an approved shared compatible directory | mcp object, type remote, enabled false | Connectivity restored; headless external-directory approval still blocks canonical reads |

Claude's staged snippet is not disabled by an invented JSON key: it remains inert because it is outside any active MCP configuration. Copying it into an active location can enable a connection and requires separate approval. No generic config merger is provided. Proposed edits must be merged against the actual destination, preserve unrelated entries, retain a preimage and verify the native result after approval. This avoids treating a credential-free snippet as permission to replace an entire config file.

The bundled skill validator could not run because PyYAML is absent. No dependency was installed. Standard-library tests checked the minimal frontmatter, matching names, description bounds, JSON/TOML parsing, disabled Codex/OpenCode flags and zero profile writes. These structural checks do not prove native skill selection or MCP connectivity.

## Compatibility evidence

The [Codex skill documentation](https://developers.openai.com/codex/skills/) describes shared user HOME/.agents/skills discovery. [Claude skill documentation](https://code.claude.com/docs/en/skills) describes native personal/project skills. [OpenCode V1 skill documentation](https://opencode.ai/v1/docs/skills/) documents its native and compatible shared locations. The latest OpenCode documentation describes a newer generation; it was not assumed to describe installed 1.18.34. Context7 returned 1.18.35 as its closest indexed source, not an exact-version runtime guarantee.

MCP formats are grounded in [Codex MCP configuration](https://developers.openai.com/codex/mcp/), [Claude MCP configuration](https://code.claude.com/docs/en/mcp), [OpenCode V1 MCP configuration](https://opencode.ai/v1/docs/mcp-servers/) and the existing inspected declarations. None of those references establishes that an endpoint is reachable, authorized or useful for every task.

## Observed native permission boundary

Follow-up evidence now distinguishes transport availability from context access. Claude1 authenticated but its headless Read/Bash requests were denied. OpenCode connected and ran fixture checks in the correct repository, but auto-rejected external-directory reads of the canonical library. The staged skill aliases also reference canonical workflow files; native format validity alone therefore does not establish usable on-demand loading under these policies.

The owner can evaluate native interactive per-operation approval, or approved native imports/generated self-contained skill material for the small public context surface. Neither option has been activated or runtime-certified here. Keep detailed workflows on demand, one authoritative canonical source, and private state outside the automatically loaded surface. Do not solve this by broadly allowing the entire ai-env directory or copying authentication. More model calls require a new budget.
