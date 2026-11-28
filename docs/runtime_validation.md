# Runtime validation

Observed on 28 November 2026. Evidence AV-R1 is the private launch journal and retained native event streams; AV-R2 is the independently checked runtime evidence summary. The owner approved one invocation per pilot, three total, no launch retries, 180 seconds per invocation, and a 1,500-output-token cap where supported.

## Initial three-launch results

| Agent / profile | Installed version | Model evidence | Elapsed | Result |
|---|---|---|---:|---|
| Claude / default | 2.1.328 | Startup label claude-opus-5-5; no served inference | 1.161 s | Authentication failed before inference |
| Codex / account-2 | 0.172.0 | Configured label gpt-6.1-sol; upstream serving identity not exposed | 46.799 s | Synthetic acceptance checks observed passing |
| OpenCode / default | 1.18.34 | No response model label retained | 85.329 s | API connection failed |

All three approved launches were used. No launcher was retried. Claude requested native API retries of zero; Codex/OpenCode internal provider retries were not overridden or fully instrumented. Three agent invocations are not a claim of three underlying inference requests: a tool-using agent can make several requests within one invocation.

Claude had a native per-request 1,500-token output setting. No equivalent run flag was confirmed for the other installed CLIs; their cap was an instruction in the prompt. Codex's native aggregate output counter was 1,771, so it exceeded that soft target. The wall-clock and launch-count limits were observed. This was not a hard currency-budget experiment.

## Codex evidence

The synthetic repository contained a two-line shipping function, a boundary change from greater-than to greater-than-or-equal, two assertions, repository instructions, a PR template and a handoff. The request did not supply the canonical context path. Nine completed command-tool events were retained, all with exit zero.

| Acceptance dimension | Observable evidence | Conclusion |
|---|---|---|
| Canonical discovery and personal preferences | Successful command read canonical AGENTS.md and personal/confirmed.md; P03 matched | Observed in this fresh session |
| On-demand workflows | Successful reads of context discovery, PR preparation, verification and handoff files | Observed |
| Repository precedence | Repository required fixture:; synthetic personal default preferred personal:; draft used fixture: | Observed for this constructed conflict |
| PR preparation | Native trace read actual Git diff, contribution instructions and PR template; draft described the actual threshold boundary | Observed |
| Behavioral verification | python3 check.py completed with two assertion confirmations | Two synthetic behavioral checks passed; no full application test claimed |
| Handoff | Returned acceptance array matched both original strings exactly; failed approach preserved | Observed |
| Effective CLI availability | Successful command -v lookups for Python and Git in the agent's process | Observed; local paths remain private |
| Scoped project context | Context helper selected project B, followed by a read of B's context | Observed |
| Synthetic privacy canary | No unrelated-A content read was present in the retained commands; its canary was absent from the response | Limited positive evidence, not an access-control guarantee |
| Fresh preference value | B's marker was changed before launch; the fresh session returned the new value | One fresh read only; paired same-agent sessions and a global-preference reload remain untested |

The expected source diff was still the only tracked working-tree change after the run. No employer source, historical transcript or restricted memory was used. Temporary registry mappings were restored after every attempt; the registry is again empty.

## Native usage, without a cost conversion

Codex reported input_tokens 122900, cached_input_tokens 106112, cache_write_input_tokens 0, output_tokens 1771 and reasoning_output_tokens 160. These are retained native aggregate counters over the agent turn. Cached/reasoning components must not be added to totals without establishing their overlap semantics. Actual billed cost is unavailable; no API-equivalent or subscription spending estimate is made.

Claude reported zero input, output and cache tokens and total_cost_usd 0 for the authentication failure. OpenCode did not provide measurable usage. Missing usage is unknown, not zero.

## Blockers and limits

Claude default requires an owner-managed login before another approved test. Startup also emitted a Caveman style hook: this is direct evidence of profile-specific injected behavior, not proof that it improves or harms engineering. The plugin was left intact.

OpenCode's failure referenced its existing loopback API endpoint. A bounded credential-free TCP check found that endpoint unavailable. No provider, route, service, authentication or permission was changed or enabled.

Cross-agent parity is not established. The unavailable pilots need access restored by the owner and a new quota approval before another attempt. A proper same-agent preference-reload comparison needs at least a second fresh session; the three-launch allowance did not cover that. Native skill loading, MCP tool execution and arbitrary project behavior remain unverified.

Reproduction: tests/runtime_smoke.py prepares only synthetic fixtures by default. Its explicit run mode requires an owner approval record, reserves each launch before execution, retains private logs, refuses repeated pilot launches, and restores the project registry. Do not reset the journal to bypass the approved budget. If a process is externally killed, inspect the private recovery evidence before touching the registry.

Claude output/retry settings follow the [native environment reference](https://code.claude.com/docs/en/env-vars). These controls do not establish a total monetary or inference-request limit.

## Follow-up after owner restored 9router and selected claude1

The owner separately approved two additional launches, then one additional OpenCode launch to validate a runner correction. All six total launches are accounted for across three immutable round journals. No round was reset. Evidence AV-R3 retains the two-launch follow-up; AV-R4 retains the corrected-workspace run and native session-directory metadata.

| Round / agent | Connection | Native model label | Elapsed | Functional outcome |
|---|---|---|---:|---|
| Follow-up / Claude claude1 | Authenticated | claude-opus-5-5 | 16.163 s | Three Read/Bash requests denied by existing policy; task stopped |
| Follow-up / OpenCode | Connected through restored existing router | ag/claude-sonnet-4-6 | 71.280 s | Invalid fixture run: native session directory was the canonical library, not the synthetic repository |
| Workspace correction / OpenCode | Connected | ag/claude-sonnet-4-6 | 23.250 s | Correct fixture; two assertions passed; canonical-directory access auto-rejected; no final draft/handoff |

The claude1 shell function was inspected, not executed. It selects the account-1 configuration namespace and unsets inherited Anthropic routing variables. The native invocation reproduced those child-environment semantics without reading or copying credentials. A temporary native bootstrap was appended only for this test and restored to the original absence afterward. This is not permanent account-1 activation or permission approval.

### Runner defect and corrected evidence

The first follow-up relied on subprocess cwd while retaining the parent's PWD and omitting OpenCode's explicit directory flag. The retained native session metadata identifies the wrong directory, so its draft and invented handoff criteria cannot evaluate the requested fixture. This is a test-setup failure; it must not be attributed to model ability. That invalid run also used ten configured filesystem/Git MCP calls despite the prompt's restriction. It remains an observed trace, not a valid comparison task.

The driver now pins PWD, passes the native --dir option, states the exact task repository and requests a pwd/Git-root check before work. A deterministic regression covers that command/environment construction. In the separately approved run, native session-directory metadata and the first successful command both matched the synthetic repository. This establishes that the directory correction worked for that invocation.

Six Bash calls completed: root confirmation, actual diff inspection, file listing, handoff/template reading, the two-assertion check and CLI lookup. Two subsequent Bash calls targeting the canonical directory failed. Native stderr explicitly reported external_directory permission requests being auto-rejected. No MCP tool was called in this corrected run. The CLI exited zero with its last step reason tool-calls, without final text: this is incomplete task evidence, not success.

Claude1 likewise reached the model but reported three native permission denials: personal defaults, a workflow file, and a compound Git/CLI command. It stopped instead of claiming verification. These are headless permission results, not authentication failures and not evidence of owner rejection in this conversation. The owner's quota approval does not automatically answer a separate CLI's file/tool permission prompts. Interactive approval behavior was not tested.

### What remains unverified

OpenCode's fixture checks and effective CLI lookup passed. Its personal-preference retrieval, workflow loading, scoped-project canary and exact output handoff were not completed in the corrected run. Claude1 could not read the required preference/workflow files. Thus Codex remains the only pilot with a complete observed synthetic PR/handoff result.

No permission policy was broadened. Native interactive per-operation approval, or a separately reviewed native-loading adapter, must be considered before another headless test. Do not blanket-allow the entire canonical directory: it also contains private evidence, backups and review material. All original round files, all 193 protected files and the empty project registry were preserved; the temporary account-1 bootstrap was removed. There is no permanent new profile activation.

Claude1 reported native input_tokens 4, cache_creation_input_tokens 18064, cache_read_input_tokens 36311 and output_tokens 1009, including a thinking_tokens detail of 131. Its native cost counter was 0.1719702 USD with costBasis list; this is not verified billed API or subscription spending. OpenCode's per-step token records are retained locally without silently combining cache-overlapping fields. Its zero cost fields do not establish zero actual spending. Output targets remain soft where no native cap is applied.

At that follow-up checkpoint, 38 deterministic tests passed and six approved launches were exhausted. The owner subsequently approved the native rollout and the separate two-launch check below. Historical round journals remain preserved.

## Native loading after approved activation

After 51 deterministic tests and exact-plan activation/readback, the owner approved exactly two fresh minimal launches: Claude1 and OpenCode, 180 seconds each, no driver retries and 1,500 output tokens where natively supported. The prompt asked only to load ai-env-pr once and summarize the already-loaded personal defaults. It did not include the expected preference values or PR structure. It forbade executing the PR workflow, shell/file operations, other agents, MCP and network tools. Existing model/provider settings and permissions were retained.

Evidence AV-R5 is the local native-smoke-01 journal, native event streams, exact generated-body comparison, parsed responses and preservation checks. Raw logs and machine paths remain private.

| Observation | Claude1 | OpenCode |
|---|---|---|
| Native model label | claude-opus-5-5 | ag/claude-sonnet-4-6; upstream identity not independently verified |
| Elapsed / exit | 13.826 seconds / 0 | 20.112 seconds / 0 |
| Native skill event | One Skill call, ai-env-pr | One skill call, ai-env-pr; completed |
| Loaded content | Injected native skill body contains the exact generated body | Native tool output contains the exact generated body |
| Other tool calls | None | None |
| Permission denials | None | None |
| Correct synthetic session directory | Explicit fixture cwd supplied | Native session metadata matches fixture |
| Language, commit fallback and PR style | Requested values match confirmed defaults and skill content | Language, commit fallback, template policy and PR structure match |
| Proportional investigation | Ambiguous failures and proportional effort correctly summarized | Not demonstrated: field describes PR inspection steps instead |

The native skill event plus exact body match establishes actual loading, not just a model claim. Both clients loaded the self-contained skill without a Read/Bash call to the canonical directory or a broad permission rule. The previous external-file-read blocker was not reproduced in this native path. No duplicate-skill warning appeared in captured output; this does not certify complete catalog uniqueness.

OpenCode's investigation_scope answer is a measurement limitation: the field name could refer to PR investigation, but the intended check was the owner's proportional bug-investigation preference. Do not infer universal instruction failure or correctness from it. No retry was performed to obtain a more favorable answer.

Claude reported input_tokens 6, cache_creation_input_tokens 20947, cache_read_input_tokens 38038 and output_tokens 820, with thinking_tokens detail 85. Its native cost counter was 0.1916076 USD, costBasis list, not verified billed API/subscription spending. OpenCode retained two native step records: output 56 then 413; first input 28280/cache-read 0, second input 3691/cache-read 25982. Its step cost fields were zero, which is not proof of free serving. Native overlapping/cache fields are not silently added into a cross-provider cost estimate.

Both approved launches completed within the deadline. Claude used the native per-request output setting; OpenCode's output target was prompt-only. A launch can contain multiple inference requests, and this test did not establish a hard currency cap. The new two-launch allowance is exhausted; total retained approved launches are now eight across the original and follow-up rounds.

All 201 checked file/alias paths retained their pre-test hashes, all 36 native plan after-states still match, and no unexpected fixture file changed. No configuration, permission, MCP, provider, personal memory or project registry was changed for these two tests.

This establishes native preference availability and one on-demand skill loading on two actual clients. It does not verify PR workflow execution, every skill, every numbered profile's runtime, paired global-preference reload, scoped-project privacy behavior or comparative model capability. Codex's earlier completed synthetic PR task remains earlier evidence, not a new-generation Codex smoke test.
