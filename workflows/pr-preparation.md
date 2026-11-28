# Pull request preparation

Establish repository root, base/head refs and the requested scope. Read applicable repository instructions, PR templates and contribution guidance before drafting.

Read standards/pr-writing.md and the relevant writing guidance. Confirmed preferences supply the concise defaults; load detailed style guidance only for this task.

Inspect the actual working-tree and branch diff. The helper python3 ~/ai-env/bin/pr-context.py --repo <workspace> --base <verified-ref> gathers local Git metadata, diff statistics, the branch diff and uncommitted changes using read-only Git commands. Untracked files are listed but their contents are not included. Read relevant untracked files locally if the proposed change requires them. Keep confidential diff output local.

Draft from the observed changes and the owner's established style. Connect the problem, resulting behavior, evidence and material limitations. Determine whether a repository template is required or optional. Preserve required repository constraints; an optional generic template must not add irrelevant structure or displace the owner's style. Distinguish tests executed, passed, failed, skipped and unknown. Do not infer a successful test from a prose completion claim.

If no repository convention is present, use the concise reference-informed PR style with the structure appropriate to the change. Write the PR in English unless the task or repository requires otherwise. Commit conventions remain repository-specific; without one, use a concise descriptive message rather than assuming a mandatory prefix.

A draft is separate from publication. Push, PR creation, review requests, merging and releases need authorization appropriate to the task. Use existing Git and gh tools within that scope. No publication command is executed by the helper.
