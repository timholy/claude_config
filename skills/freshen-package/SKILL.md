---
description: >
  Orchestrate full Julia package freshening: gitignore, deprecations, Aqua, ExplicitImports, struct mutability, design/API/integration reviews, generic indexing, coverage, docstrings, documentation, and formatting
---

Walk through the following package maintenance steps for the Julia package in the current directory. The package module name is determined by reading `Project.toml`.

Progress is kept in `.claude/freshen-package-status`, one `STATUS: step title` line per step below, in order (STATUS ∈ TODO/Optional/DONE, matching the headers). Create it if missing.

Perform the next step whose status is not DONE. If it is Optional, ask the user for their intent, moving to the next if it is declined.

After completing a step:

- mark it "DONE" in `.claude/freshen-package-status`
- if there are unmerged changes, propose a commit message and ask whether a commit should be made
- if no steps remain, inform the user about the current status and ask permission to delete `.claude/freshen-package-status`
- otherwise continue to the next step in this session. Stop and suggest `/clear` plus a re-run of `/freshen-package` only before one of the three reviews, which should start from fresh context: a review started in the session that just edited the code tends to accept those edits instead of judging them. `.claude/freshen-package-status` carries progress between sessions.

The ordering rationale: cheap deterministic cleanup runs first to clear the deck and to handle the things the reviews would otherwise duplicate (Aqua, ExplicitImports). The three reviews then run on cleaned-up code while the user's attention is fresh — these are the highest-judgment steps. API-dependent finishing work (generic-indexing tests, coverage, docstrings, docs) runs after the reviews so it targets the settled API; generic-indexing tests come first in that group so their `src/` fixes and new tests are in place before coverage measures them. Runic formatting is last so the substantive modernization can be bundled into a small number of PRs without being interrupted by the runic step's forced merge to the default branch.

Each review writes a plan that `/review-implement` consumes. Mark the review DONE only after that plan is fully implemented, because the later steps assume the API is settled. Review plan and session files (`*_REVIEW_PLAN.md`, `*_SESSION.md`) go in `.git/info/exclude`, not in commits.

---

### TODO: update .gitignore
Run `/freshen-gitignore`.

---

### TODO: remove deprecations

Search for `@deprecate` and `Base.depwarn` in `src/`.

For each deprecated operation found:
- Remove the deprecation
- Migrate or remove any associated tests (remove if the test's sole purpose was to verify the deprecated syntax and the new functionality is already fully covered; otherwise migrate to test the replacement)
- Update callers within the package if any

This step runs *before* the reviews because `/review-implement` may add new deprecation shims for breaking changes; those should remain in place for the current release cycle and be removed by the *next* freshening pass.

---

### TODO: add Aqua.jl
Run `/freshen-aqua`.

---

### TODO: add ExplicitImports.jl
Run `/freshen-explicit-imports`.

---

### TODO: limit struct mutability
Run `/limit-struct-mutability`.

---

### Optional: design review

Run `/review-design`.

---

### Optional: API review

Run `/review-api`.

---

### Optional: integration review

Run `/review-integration`.

---

### TODO: enforce generic indexing
Run `/freshen-generic-axes`.

---

### TODO: improve test coverage
Run `/freshen-coverage`.

---

### TODO: add and improve docstrings
Run `/freshen-docstrings`.

---

### TODO: add or improve documentation
Run `/freshen-docs`.

---

### TODO: format with runic
Run `/freshen-runic`.

This step requires a PR to merge before continuing. Pause and wait for the user to confirm the merge.
