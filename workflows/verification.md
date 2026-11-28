# Verification and evidence reporting

Select evidence appropriate to the objective and risk. Start with the repository's existing checks and the actual acceptance criteria. A higher verification level is not mandatory for every task.

Record each check with its exact command or observation, scope, time, execution status, result and evidence reference. Separate fields as follows.

- Execution status is executed, skipped or unknown.
- Result is passed, failed or unknown.
- A skipped check records its reason and has unknown result.
- A running or interrupted check has unknown result until observed otherwise.

V1 static inspection, V2 deterministic lint/type/compiler/build checks, V3 behavioral tests and V4 runtime evidence tied to acceptance criteria describe different evidence. V0 means none observed. Searches locate evidence and do not themselves verify behavior.

Check exits, assertion output and artifacts. Shell-wrapper success does not establish that every nested check ran. An empty or skipped test suite can exit zero. A command pass does not establish whole-task success.

For an unresolved defect, record the hypothesis, discriminating experiment and result. Preserve failed approaches relevant to the next attempt. Reuse matching existing investigation and verification skills rather than inventing extra process.

Report the strongest supported conclusion and remaining uncertainty. Inspect a relevant diff when changes are part of the task.
