# Personalization consolidation

Historical consolidation snapshot. The owner subsequently resolved the four decisions and confirmed six preferences in [Confirmed personalization update](confirmed_personalization_update.md). The topic IDs and pending language below describe that earlier review, not the current approval state. New PREF-05/PREF-06 mean universal writing/UI; the old verification/continuity topic IDs remain in the legacy review namespace. Historical measurements and source-candidate statuses are preserved.

Evidence AV-P1 is the original pending queue; AV-P2 is a new local-only line/group index with source hashes. All 737 candidate references were recovered from their authorized local sources with zero hash or line-recovery failures. No confidential source text was sent to a model.

## Reduction and scope

| Measure | Count |
|---|---:|
| Original lexical candidate rows | 737 |
| Distinct source/line positions | 681 |
| Distinct exact text lines | 346 |
| Distinct whitespace/bullet-normalized lines | 346 |
| Rows scoped to their source project | 729 |
| Rows from global instruction files | 8 |
| Distinct global source/line positions | 7 |

Fifty-six rows repeat a position under multiple lexical categories. A further 335 positions share exact text with another position. Equal wording is a deduplication fact, not proof of shared scope, owner authorship, independent endorsement or continued validity. The original queue and all seven confirmed goals remain unchanged.

Closed-vocabulary topic clustering groups related PR, commit, language, investigation, verification and continuity evidence. It is not a general semantic-equivalence classifier. Restricted project material remains owner-only; semantic merging and global promotion are deliberately not inferred from a repeated phrase.

## Four owner decisions

The concise local review is personal/review/owner_review.md. It has six topics, four decisions and links to private evidence cards. Candidate wording and examples are constructed proposals, not verbatim recovered instructions.

| ID | Consolidated proposal | Evidence / scope | Decision and uncertainty |
|---|---|---|---|
| PREF-01 | Factual PR title; concise problem, resulting behavior and verification; repository template applies | PR-body topic: 27 lexical rows / 21 distinct lines, all project-scoped | Choose personal fallback wording or retain repository-only conventions. No title-specific historical rule was established. |
| PREF-02 | Repository commit convention remains authoritative; decide whether Conventional Commits is a fallback | Commit-format topic: 18 rows / 13 distinct lines, all project-scoped | A global format is unconfirmed; do not treat a project's format as universal. |
| PREF-03 | Concise interaction; explicitly decide conversation and artifact language defaults | Concise: 9 distinct lines; Indonesian: 17; English: 9. Only conciseness has global-file matches | P03 already confirms low-friction conciseness. Language remains pending and may differ by artifact/project. |
| PREF-04 | For ambiguous failures, investigate a plausible cause before editing and stop at the authorized result or a specific blocker | Investigation topic: 57 rows / 10 distinct lines; no global-file match | Approve proportional, task-dependent wording or keep it contextual. Repeated agent-generated memory is not direct owner approval. |

PREF-05 groups verification evidence (124 rows / 60 distinct lines, two global-file matches). The existing owner-requested verification workflow and P05 already distinguish evidence and unknowns. PREF-06 groups continuity (13 rows / five distinct lines); the owner-requested handoff workflow already preserves acceptance criteria and failed approaches. Neither topic requires automatically promoting the recovered memory into personal authority.

Examples for review: a title describing the threshold fix; a PR body mentioning the two observed assertions; a task-dependent root-cause trace; a handoff carrying both exact acceptance criteria. These examples contain no employer details.

## Conflicts and freshness

English/Indonesian patterns can describe different artifacts rather than conflicting global preferences. Commit formats can be intentional project constraints. Strict investigate-before-edit wording can conflict with proportional effort on an obvious change. These are potential scope conflicts requiring review, not proven contradictory owner instructions.

All referenced source hashes matched. That proves provenance, not freshness. Source modification times and lexical mentions of old work cannot establish that a preference is obsolete; historical task progress and project knowledge stay scoped and non-authoritative. No inferred candidate was approved, copied into confirmed defaults, or deployed.

Opaque provenance examples: PR body C-ee6bead9132fa799; commits C-5ccef23fad395693; concise interaction C-fa98a580d55f8a3a; investigation C-8b00a69c6b304458; verification C-17326cc6de6d96a2; continuity C-f3721a7f1200fc31. Private cards retain original source IDs, positions, scopes and excerpts. Exact/concept counts are overlapping evidence groups, not population-wide behavioral estimates.
