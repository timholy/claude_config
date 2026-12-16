---
name: new-analysis-implement
disable-model-invocation: true
description: >
  Use this skill when the user wants to implement the next step of a planned analysis project.
  This skill reads the plan, implements
  the next chunk (or several trivial ones), updates the plan, and prepares a clean handoff for the next session.
  Only use this skill when an ANALYSIS_PLAN.md exists in the project and the user wants to make
  progress — do not implement ad hoc without it.
# Recommended invocation: opus model, /effort medium
---

# New Analysis Implement

## Step 1: Orient

Read `ANALYSIS_PLAN.md` (maturity target, `Plan files`, Working stance, Working
knowledge, Target Outputs, Open Questions, next ready chunk) and
`ANALYSIS_SESSION.md` if present. The next ready chunk is the first with status
`not-started` whose dependencies are all `complete`.

Chunks have a slim schema: `Description`, `Status`, `Notes` are always present;
`Inputs`, `Outputs`, `Depends on`, `Verification strategy` appear only when
they carry information beyond `Description`. Treat absent fields as "see
Description" / "none" / "implementer's choice".

If `ANALYSIS_PLAN.md` does not exist, stop and tell the user to run `/new-analysis-plan` first.

If all chunks are `complete`, report that all chunks are complete.

## Step 2: State the Plan

Before coding, state the chunk, its inputs and outputs, and the verification
plan. Stop for confirmation only if the plan and Working stance leave a real
ambiguity.

## Special case: fixing a reported bug

If the user reports that code failed on real data after tests passed, treat this as a
two-part task before touching any fix:

1. **Diagnose the test gap.** Ask: what would a test have looked like that caught this
   failure? If the failure mode can be reproduced with synthetic or in-repo data, write
   a failing test *first* — before changing any logic. This makes the fix verifiable and
   prevents the same class of bug from silently reappearing.

2. **Fix the bug so the new test passes.** Then verify the full suite still passes.

If the failure genuinely requires real external data that cannot be captured in a
portable test, document the gap in the session notes instead of skipping silently.

## Step 3: Implement

Implement the chunk. The maturity target governs several decisions below — read it from the
plan and apply the corresponding behavior throughout.

### Code placement

**For `script` target:**
- Write code directly in scripts or notebooks in the project root or a `scripts/` folder
- No package structure required

**For `package` and `releasable-package` targets:**
- Analysis logic (functions, types, constants) belongs in `src/` (or the language equivalent)
- Scripts that run the analysis belong in `scripts/` and should be thin:
  import the package, call functions, save outputs
- Tests belong in `test/` or `tests/` and must be runnable by the standard test runner
- **Never write substantive logic in a script that belongs in the package**

### Code quality

- Add a docstring or comment block to every public function describing its contract:
  what it expects, what it returns, what it assumes
- **Comments, docstrings, and commit messages describe the code, not the plan**: never
  cite `CHUNK-XXX`, the plan or session files, "as planned", or what the code used to
  be, because the plan may be gitignored or deleted. See `rules/code-comments.md`.
- For `releasable-package` targets: docstrings must be complete and follow the language
  convention (Julia: `"""..."""` above the function; Python: NumPy or Google style;
  R: roxygen2; MATLAB: leading comment block)
- Do not add dependencies not already in the environment without flagging it to the user

### Visualization and alignment outputs

Consult the plan's `Target Outputs` section. If the current chunk is meant to
produce a specified output, build it to that contract. If the project is
exploratory, prefer building **composable visualization primitives** — reusable
functions that extract and render one meaningful unit — over one-off scripts, so
later requests can be assembled cheaply. Where possible, cleanly separate the
three key concerns: *what* is plotted (translating data into plot components),
*how* it is plotted (styling decisions), and *where* it appears (figure layout).
Keep the primitive ignorant of the figure: have it draw into a target the caller
supplies (or return a composable object), rather than manufacturing its own, so
the same primitive serves both a quick diagnostic and a multi-panel layout.

Distinguish durable from ephemeral:
- **Durable** outputs (a figure the user will keep, a reproducible script) belong
  in `scripts/` for `package` targets and should be committed.
- **Ephemeral** diagnostics — a quick view to confirm a step worked or to inform
  a single decision — can be produced live from the interactive session
  (REPL/notebook) and left to flush when it exits. Do not accumulate a clutter of
  near-duplicate figure scripts.

When a chunk produces something visual or auditory, proactively offer to show or
play it for the user — surfacing it is what keeps the two of you aligned. A
result that stays unseen in the session has no value.

### Verification (moderate stance)

Test where the correct output is knowable and other chunks depend on it. For
visual or genuinely exploratory output, note "manual review" and why.

**Test portability — required for `package` and `releasable-package` targets:**

Committed tests must be **portable**: they must pass on any machine, without access
to external data files, downloaded datasets, or outputs produced by a prior analysis run.

- **Prefer synthetic ground-truth fixtures**: construct small in-memory inputs whose
  correct outputs can be computed analytically, by a simpler reference formula, or by
  inspection. Encode both the input and the expected output directly in the test file.
- **Validate on real data during development, but do not commit that as a test.**
  Running a function on your actual dataset to sanity-check it is good practice; turning
  that run into a committed test that opens a file outside the repo is not.
- **For I/O functions**, construct a minimal in-memory or in-repo fixture (a short string
  literal, a tiny synthetic array written to a `tempname()` / `tmp_path`) rather than
  pointing at a real data file.
- **For algorithms**, if an exact analytical answer exists, test against it; if not,
  test structural properties (monotonicity, symmetry, conservation law, round-trip
  invertibility) that hold for any valid input.

**In all cases:**
- Add at least lightweight assertions (input shape, type checks, non-null returns) even
  where full tests aren't warranted
- Verify behavior on real or representative data during development before marking a
  chunk complete, but record that verification in the session notes, not in the test suite
- For `package`/`releasable-package` targets: unless the user has specified otherwise,
  the portable test runner must pass cleanly before the chunk is marked `complete` —
  not just the new tests, but the full suite

Julia: run `test/runtests.jl` in the MCP session during development, and `Pkg.test()` only
for the final check. Build the documentation if that's done on CI.
R/MATLAB: prefer testthat/matlab.unittest; fall back to inline `stopifnot`/`assert`
if the project doesn't use them.

### Scope discipline

Keep the diff to this chunk so it commits as one reviewable unit. Handle adjacent
findings per the Working stance (default: record them in Open Questions). If the
chunk is larger than expected, split off a new chunk.

## Step 4: Update the Plan

After each chunk, update `ANALYSIS_PLAN.md`:

1. Change the chunk's `Status` from `not-started` → `complete` (or `blocked` if you hit
   an unresolvable issue)
2. Fill in the chunk's `Notes` field with:
   - Any decisions made during implementation (e.g., "chose sparse matrix format for
     memory reasons")
   - Any deviations from the original plan
   - Anything the next chunk's implementer needs to know
3. If you created new chunks (scope split or discovered work), add them with status
   `not-started` in the correct dependency order
4. Add any new unresolved issues to `Open Questions`
5. Append one line to the session ledger at the bottom of the plan:
   ```
   - YYYY-MM-DD CHUNK-XXX (name) → next: CHUNK-YYY
   ```
   Detailed prose belongs in `ANALYSIS_SESSION.md` (Step 5), not here.
6. **Working knowledge check**: did anything emerge in this chunk that future
   chunks would reach a wrong conclusion without? Examples: a correction to a
   prior misconception about how the data or ground truth was generated; a
   non-obvious property of an upstream input; a domain fact that surprised you.
   If yes, append a dated bullet to the plan's `Working knowledge` section
   (`- YYYY-MM-DD (CHUNK-XXX): [fact + implication]`). The bar is "future
   sessions need this to think correctly", not "interesting observation" —
   chunk-local lessons stay in chunk Notes.

## Step 5: Write the Session Handoff

Whenever you stop (Step 6), write (or overwrite) `ANALYSIS_SESSION.md` with a
handoff note for the next session. This file should be self-contained — assume the
next session has no memory of this one. If several chunks were completed since the
last handoff, list each under "What was just completed".

```markdown
# Session Handoff — [date]

## Project maturity target
[`script` / `package` / `releasable-package`] — [package name, or "n/a"]

## What was just completed
CHUNK-XXX: [name]
[2–3 sentences describing what was implemented and how it works]

## Key decisions made
- [Decision and rationale]
- [Decision and rationale]

## State of the codebase
- Files created or modified: [list]
- Package loads cleanly: [yes / not applicable]
- Test suite passes: [yes / not applicable / blocked — see below]
- Entry point(s): [e.g., "run `julia scripts/reproduce_fig1.jl` to execute end to end"]
- Known issues: [or "none"]

## Next chunk
CHUNK-XXX: [name]
[Brief description of what it needs to do and what inputs it will use]

## Watch out for
[Any gotchas, fragile assumptions, or things the next session should know before touching the code]
```

## Step 6: Stop or Continue

After finishing a chunk, decide whether to stop for review or continue. Review cost
should scale with the risk of the change.

- **Continue** after a chunk whose diff is small and mechanical (a rename, a one-line
  fix, a docstring edit, no behavior change): summarize it in a line, update its
  status, and move to the next ready chunk. When several such chunks accumulate,
  present them together for one review and commit.
- **Stop** after a chunk that changes behavior, touches a public interface, or
  required a judgment call: report what was done and how it was verified (if
  relevant, whether the full test suite passes), preview the next chunk in one
  line, invite a commit, and continue only if the user says so.
- **Always stop** when a chunk's outcome is a choice only the user can make, on test
  failures, at a `blocked` chunk, and at the end of the plan.

Refresh `ANALYSIS_SESSION.md` whenever you stop, not after every chunk. State lives in
the plan and handoff files, so `/new-analysis-implement` resumes equally well in this
session or after `/clear`.

When inviting a commit, follow the plan's `Plan files` field: if `committed`, include
the plan and handoff updates; if `excluded`, keep both files out of the commit and make
sure they are listed in `.git/info/exclude`. If the field is missing, ask once and record
the answer in the plan.

If you draft the commit message, write it so a reader with only the repo (no
plan file) can understand it: describe the *change* and its *motivation*, not
its chunk ID or position in the plan.

If you proposed an end-to-end command the user can run on real data, ask them
to try it before committing — failures here often expose gaps the synthetic
tests missed; diagnose, add a regression test (if reproducible without external
data), then fix while context is still live.

If the chunk was marked `blocked` instead of `complete`, explain the blocker
clearly and suggest how the user might resolve it (manually, by revising the
plan, or by asking for help) before the next session begins.
