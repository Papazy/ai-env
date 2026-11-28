# Confirmed personalization update

The owner directly confirmed PREF-01 through PREF-06 on 28 November 2026. Approval reference OWNER-PERSONALIZATION-2026-11-28 is recorded in personal/approvals.json. The seven existing operating goals remain intact.

## Reusable PR style

All three owner-selected references were retrieved through existing authorized GitHub access and processed locally. Their URLs, repository identifiers, titles and descriptions remain private.

| Observed feature | Three-reference result |
|---|---|
| Title form | fix(area): specific description; no terminal punctuation |
| Title length | 10–16 whitespace-delimited words; 73–100 characters |
| Description length | 62–75 whitespace-delimited words; 468–474 characters |
| Structure | One change-specific second-level heading; third-level Problem and Fix headings; one closing line |
| Detail | 3–4 bullets; 5–8 inline code spans; blank lines between sections |
| Other formatting | No checkboxes, numbered lists, bold spans or links in these samples |
| Verification wording | None detected in the reference descriptions; no conclusion about actual checks or outcomes |

The resulting default is a natural, specific title and a compact explanation of the problem and fix. Preserve useful technical detail with short bullets and backticks. Use the observed heading structure when it suits the change; avoid imposing a generic template or a fixed length. The samples are all bug fixes, so they do not establish a universal title prefix or a structure for every feature or documentation PR. Verification statements must come from actual task evidence.

## Canonical changes

- personal/confirmed.md contains concise confirmed defaults for PRs, commits, language, investigation, universal writing and visual design.
- personal/approvals.json separates direct owner confirmation from observed PR patterns and proposed UI implementation guidance.
- standards/pr-writing.md, writing.md and ui-design.md hold details on demand; standards/README.md and AGENTS.md route to them.
- workflows/pr-preparation.md now distinguishes required repository constraints from optional templates and uses the owner's style.
- The private owner review records that the four former decisions were resolved by the new explicit wording. No historical lexical candidate was bulk-approved.

PREF-02 confirms repository-specific commits with a concise descriptive fallback, not a global Conventional Commits mandate. PREF-03 confirms Indonesian conversation and English technical artifacts with task/repository exceptions. PREF-04 confirms proportional investigation. PREF-05 applies to all writing. PREF-06 confirms product-specific design priorities and practical defaults; its detailed application checklist remains proposed.

## Validation and limits

The existing 38 deterministic tests pass. Additional checks validate canonical document references, the six approval records, unchanged profile files and private Git exclusions. The Git diff and staged content are inspected for private references, copied examples and secret/path patterns before publication. No model call, skill installation, provider change or profile synchronization is part of this update. Existing runtime permission limitations remain unresolved.

The PR observations are based on three curated examples, not a population estimate. A short closing line is structurally present; its private content is not generalized into a new rule. Source hashes and exact reference mappings remain local. Native behavior and rendering of a future UI have not been tested by this documentation change.
