# Pull request writing

Owner-confirmed PREF-01, PREF-03 and PREF-05. Three owner-selected bug-fix references were inspected locally. Their private titles, descriptions, repository details and URLs are not reproduced here.

## Observed reference style

- Titles use fix(area): followed by a specific description. The samples contain 10–16 words and 73–100 characters, without terminal punctuation. Those are observations, not length limits or a requirement to use fix for other kinds of work.
- Descriptions are compact: 62–75 whitespace-delimited words in the samples, with one change-specific second-level heading, third-level Problem and Fix headings, and 3–4 bullets in total. One additional closing line is present.
- Backticks identify concrete technical terms. The descriptions avoid a generic This PR introduction, checkbox lists, nested numbered procedures and multiple boilerplate sections.

## Apply the style

Name the concrete change in a natural, professional title. Use a repository's established type/scope prefix when applicable; do not invent a prefix or strip needed context just to shorten the title.

For a bug fix needing explanation, a brief change heading with Problem and Fix sections and a few factual bullets matches the references. Explain the observed problem and the resulting behavior or responsible change. Use another compact structure when it better fits a feature, review or documentation task. This is a style reference, not a form to fill in for every PR.

Inspect the actual diff and applicable repository requirements before drafting. Follow a required repository format, keeping its content concise. If a generic template is optional and would add irrelevant sections, use the owner's established style instead. Resolve a material conflict explicitly.

The reference descriptions do not mention tests or verification. That absence establishes neither whether checks ran nor whether a task succeeded. Include relevant verification evidence or a material unverified limitation when it matters, in a short line or suitable section. Report only what is observed; never copy a testing claim from an example.

Keep employer details in the PR's authorized repository context. Reusable personal standards must not contain private examples, ticket details, source snippets or internal links. Publication still needs authorization appropriate to the current task.
