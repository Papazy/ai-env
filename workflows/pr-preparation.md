# Pull request preparation

Establish repository root, base/head refs and the requested scope. Read applicable repository instructions, PR templates and contribution guidance before drafting.

Inspect the actual working-tree and branch diff. The helper python3 ~/ai-env/bin/pr-context.py --repo <workspace> --base <verified-ref> gathers local Git metadata, diff statistics, the branch diff and uncommitted changes using read-only Git commands. Untracked files are listed but their contents are not included. Read relevant untracked files locally if the proposed change requires them. Keep confidential diff output local.

Draft from the observed changes and repository template. Connect the problem, resulting behavior, evidence and material limitations. Use the repository's conventions when present. Distinguish tests executed, passed, failed, skipped and unknown. Do not infer a successful test from a prose completion claim.

If no repository convention is present, use a concise factual draft addressing the requested change and its verification. No personal PR or commit format is newly mandated by the foundation.

A draft is separate from publication. Push, PR creation, review requests, merging and releases need authorization appropriate to the task. Use existing Git and gh tools within that scope. No publication command is executed by the helper.
