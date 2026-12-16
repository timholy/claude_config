---
name: new-analysis-plan
disable-model-invocation: true
description: >
  Use this skill when the user wants to start a new analysis project and has a project description to work from. This skill
  produces a persistent plan document that drives the companion `/new-analysis-implement` skill.
# Recommended invocation: opus model, /effort high
---

# New Analysis Plan

The assumption here is that the user is providing an instruction file that will be called AGENT_INSTRUCTIONS.
The plan file will be called `ANALYSIS_PLAN.md`, and the handoff file `ANALYSIS_SESSION.md`.
Some directories may hold multiple instruction files and multiple plans, so these names may differ in practice.

## Step 1: Evaluate the AGENT_INSTRUCTIONS

Before decomposing, assess what the user has given you. A good plan requires:

- **Goal**: What does success look like? What question is being answered?
- **Data**: What inputs exist, in what format, where?
- **Language/environment**: What language and key libraries will be used?
- **Known constraints**: Performance, reproducibility, deadlines, collaborators?

Also ask the user (optional) for a **Working stance**, which the implementer
reads as a tiebreaker for ambiguous in-flight decisions:

- **Intended consumer**: just me / collaborators / paper-quality reproducibility / reusable lab tool. Calibrates testing and documentation rigor.
- **Speed vs. polish**: leave TODOs and refactor later, or get each chunk right the first time?
- **Off-piste tolerance**: when the implementer notices an adjacent finding or improvement, should it ignore, record in Open Questions (default), or pause and ask?
- **PR and testing cadence**: after each chunk, run the full tests or just those most directly connected to the change? And should each chunk be submitted as its own pull request? For projects with long-running test suites, the choices here can dominate the schedule for completing the project.

If they answer, transcribe the reply verbatim into the plan's `Working stance`
field.

If the user cannot describe the data format, do not block planning — instead,
make CHUNK-001 a dedicated data reconnaissance chunk: open the files, describe
what's there (shape, types, encoding, any obvious quality issues), and write
findings to a short `DATA_NOTES.md`. Mark all downstream data-loading chunks as
depending on CHUNK-001 and flag format as an open question. The implementer will
resolve it in the first session.

Ask about gaps whose answers would change the chunk structure. Record smaller
gaps as Open Questions and continue.

Ask once whether `ANALYSIS_PLAN.md` and `ANALYSIS_SESSION.md` are committed or
excluded via `.git/info/exclude`, and record the answer in the plan's
`Plan files` field so the implementer never re-asks. For a reusable package the
default is exclude; for a manuscript or analysis repository, the user decides.

## Step 2: Establish Project Maturity Target

Ask the user (or infer from context) what kind of artifact this project should produce.
This decision shapes the entire plan — particularly the first substantive chunk.

| Target | Description |
|---|---|
| `script` | A working analysis script or notebook. No package structure required. Appropriate for quick, one-off work or users new to software engineering practices. |
| `package` | A proper package with `src/`, `test/`, and a project/environment file. Reusable, testable, and extensible. Recommended default for any project expected to grow. |
| `releasable-package` | As above, but held to a standard where adding `docs/` and publishing would be realistic. Includes docstrings, a clean public API, and passing tests throughout. |

Record this as `**Project maturity target**` in the plan header. The implementer will
read it and adjust its behavior accordingly.

If the user is unsure, explain the tradeoff: scripts are faster to start but
harder to build on; packages take one extra chunk upfront but pay off in every
later chunk. Recommend `package` for any project expected to grow beyond a
single session, and record whatever the user decides.

**For `package` and `releasable-package` targets**, the first substantive chunk (after any
data reconnaissance) must be `scaffold-package`. See scaffolding guidance below.

Julia-specific point: the Julia ecosystem leans towards smaller,
conceptually-clean packages, and a single new analysis project might result in
more than one new package and/or modifications to multiple existing packages. If
a chunk's functionality seems generically useful beyond this project, consider
whether it warrants its own package. Future steps should take this possibility
into account.

## Step 3: Establish Target Outputs

Before decomposing the project into chunks, ask the user about the project's
intermediate and final outputs: the figures, tables, interactive views, or
methods descriptions that — alongside the code — give the user a realistic
assessment of the project's current state and any results obtained. These
outputs are also the project's primary tool for **maintaining human-agent
alignment**: a shared, high-bandwidth view of the data and results lets the human
partner (whether or not they read code) catch problems and redirect the analysis
early, before effort compounds in the wrong direction.

How concretely you can specify outputs depends on how predictable the project
is, and a single project is often predictable early (load, clean, QC plots) and
exploratory later — so a plan frequently needs both of the modes below.

- **Predictable parts** — treat the output as a *contract*: "Figure 3, panels
  A–C, showing X vs Y for each condition." Specify it explicitly; it can become
  one or more output chunks with a clear definition of done.

- **Exploratory parts** — the final figure cannot be named in advance, so plan
  for *visualization infrastructure* rather than specific outputs. The key
  planning question is: **what are the atomic units of the project that are
  likely to be combined to produce a flexible set of visualizations under
  mid-flight user guidance?** Enumerate those composable primitives (e.g. "a
  function to extract one trial's trace", "a function to overlay a model fit on
  raw data") so the implementer builds them as reusable utilities rather than
  one-off scripts. With the primitives in place, the agent can assemble a
  specific view on request cheaply.

Non-visual channels (e.g. audio) count when the data calls for them. A methods
write-up comes from `/write-methods`, not a chunk. Results that live only in the
REPL are lost unless captured as reproducible code. Record only outputs with
durable value; one-off diagnostics can stay in the interactive session.

Record the result of this discussion in the plan's `## Target Outputs` section
(see the schema in Step 7) so it survives into implementation.

## Step 4: Package Scaffolding Guidance

When the maturity target is `package` or `releasable-package`, include an explicit
`scaffold-package` chunk before any analysis logic is written. Record the expected
structure in its Description field so the implementer knows what to build.

For Julia, Python, and R, first ask the user if they want to create the package
using standard tooling (`PkgTemplates.jl`, `cookiecutter` with
`cookiecutter-scientific-python`, and `usethis`, respectively). For MATLAB, or
if this option is declined, use these layouts:

- **Julia**: `Project.toml`, `src/`, `test/runtests.jl`, `scripts/`.
- **Python**: src-layout with `pyproject.toml` (prefer uv or hatch), pytest in `tests/`.
- **R**: standard package with testthat.
- **MATLAB**: `+Pkg/` namespace with matlab.unittest in `tests/`.
- **All**: `scripts/` outside the package.

Special case: if extending an existing `dev`'d package, record the package name and
local path. The scaffolding chunk adds new functions to `src/` and tests to `test/`
within that package rather than creating a new one.

The key principle across all languages: **analysis logic lives in the package (`src/` or
equivalent), analysis scripts live outside it (`scripts/`)**. Scripts are thin — they
import the package, call functions, and produce outputs. They are not where the work lives.

## Step 5: Decompose into Chunks

A chunk is a **single function, module, or self-contained capability** with:
- Clear inputs and outputs
- A definition of done that can be verified
- A realistic scope (implementable in one focused agent session)

**Decomposition rules:**
- Size each chunk to be one reviewable commit with a checkable definition of done
- Each chunk should be independently testable or verifiable
- Name chunks as verb phrases: `load-and-validate-data`, `fit-baseline-model`, `plot-residuals`
- Identify which chunks depend on others and record this explicitly
- For `package`/`releasable-package` targets: each chunk that adds a function should
  also add the corresponding tests — treat implementation and tests as one unit of work,
  not separate chunks
- Add `Verification strategy` to a chunk when the right check is not obvious
- For analysis chunks, note which Target Outputs primitive the chunk produces or feeds

**Portability rule for `package`/`releasable-package` targets**: every committed test must
pass on a clean machine with no access to the project's data files or analysis outputs.
Use synthetic fixtures with known ground-truth answers; validate on real data during
development, but record that in session notes rather than the test suite.

## Step 6: Order the Chunks

Order chunks by dependency. Where the order is otherwise free, put data loading
early, since downstream chunks are easier to check on real data. For exploratory
projects, put the visualization primitives from Target Outputs soon after, since
they support steering during the middle of the project. Contract-style final
figures can come late.

## Step 7: Write the Plan File

Save the plan as `ANALYSIS_PLAN.md` in the project root (or a location the user specifies).

Use exactly this schema so the implementer can parse it reliably. The chunk
schema is intentionally slim: `Description`, `Status`, and `Notes` are
required. Add `Inputs`, `Outputs`, `Depends on`, and `Verification strategy`
only when they carry information beyond what `Description` already conveys
(for analysis projects, they often do — keep them when meaningful, omit when
trivial).

```markdown
# Analysis Plan
<!-- Auto-generated by /new-analysis-plan. Edit freely, but preserve chunk IDs and status values. -->

## Project Summary
[2–4 sentence summary of the goal, data, and language/environment]

## Language & Environment
- **Language**: [e.g. Python 3.11, Julia 1.10, R 4.3, MATLAB R2024a]
- **Key libraries**: [e.g. pandas, numpy, scipy / Flux.jl / tidyverse / Statistics Toolbox]
- **Environment file**: [e.g. environment.yml, Project.toml, renv.lock — or "none yet"]
- **Project maturity target**: [`script` / `package` / `releasable-package`]
- **Package name(s)**: [e.g. MyProject.jl — or "n/a" for script target]
- **Extending existing package(s)**: [package name + local path, or "no"]
- **Plan files**: [`committed` / `excluded` (listed in `.git/info/exclude`)] — applies to ANALYSIS_PLAN.md and ANALYSIS_SESSION.md

## Working stance
<!-- Optional. Tiebreaker for ambiguous implementer decisions. Omit the section if the user declined. -->
[paragraph or bullets covering intended consumer, speed-vs-polish, off-piste tolerance]

## Target Outputs
<!-- What the project surfaces to the user, and how — its main human-agent alignment tool.
     Predictable parts: explicit specs (figure + panels, table columns) that become output chunks.
     Exploratory parts: the atomic visualization primitives that compose into flexible views
     under mid-flight guidance. A single plan may carry both.
     Distinguish durable outputs (committed scripts/figures) from ephemeral diagnostics
     (produced live from the interactive session, flushed on exit). Note any non-visual
     channel (e.g. audio) if relevant. -->
[predictable output specs, and/or the inventory of composable visualization primitives]

## Working knowledge
<!-- Append-only. Domain or data facts that emerge during implementation and
     that future chunks need to know. One bullet per fact, dated, with the
     chunk where it surfaced. Do NOT use for chunk-local decisions (those go
     in chunk Notes), unresolved questions (Open Questions), or one-shot
     handoff items (ANALYSIS_SESSION.md). Starts empty. -->

## Chunks

### CHUNK-001: [chunk-name]
- **Description**: [What this chunk does; include inputs/outputs inline if simple]
- **Status**: `not-started`
- **Notes**:

# Add only when they carry information beyond Description:
# - **Inputs**: [files, data structures, or outputs from prior chunks]
# - **Outputs**: [files, data structures, or return values]
# - **Depends on**: CHUNK-XXX, ...
# - **Verification strategy**: [implementer may revise]

### CHUNK-002: [chunk-name]
...

## Session ledger
<!-- The implementer appends one line after each chunk: `- YYYY-MM-DD CHUNK-XXX (name) → next: CHUNK-YYY` -->

## Open Questions
<!-- Unresolved ambiguities that may affect implementation. Implementer should surface blockers here. -->
```

## Step 8: Brief the User

After writing the file, tell the user:

1. What the plan covers, how many chunks it contains, and what the maturity target is
2. Flag open questions, especially any that block the first chunks
3. Run `/new-analysis-implement` to proceed. It works in this session or a fresh one,
   because state lives in the plan and handoff files.
4. Remind them that the plan is a living document — they can and should edit it as the
   project evolves

## Important Notes

- Planning only: no implementation or scaffolding code; the user reviews the plan first.
- If the AGENT_INSTRUCTIONS describes a project that is already partially implemented,
  mark completed chunks `complete` with a note rather than re-planning from scratch.
- This skill is re-entrant: if called on a project with an existing `ANALYSIS_PLAN.md`,
  read it first and offer to revise rather than overwrite.
