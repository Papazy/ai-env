# Runtime validation

Observed on 28 November 2026. Evidence AV-R1 is the private launch journal and retained native event streams; AV-R2 is the independently checked runtime evidence summary. The owner approved one invocation per pilot, three total, no launch retries, 180 seconds per invocation, and a 1,500-output-token cap where supported.

## Actual results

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
