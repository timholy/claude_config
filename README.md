This repository holds my personal configuration for agentic coding. Unless you are a scientist or Julia user, it may not be relevant for you.

I'm making it public for the benefit of people in my laboratory and any other users who might want to learn from it. However, it is not intended to be a common resource, and issues/pull requests may be ignored. However, you are welcome to copy or fork this as you see fit (see LICENSE.md).

For me, this repo is my `~/.claude` folder with a lot of required material `git-ignore`d; if you want to use tools from here, either copy the useful bits into your own `~/.claude` or rename your existing `~/.claude` to a temporary name, clone your fork of this repo as your `~/.claude`, and then manually copy all the missing pieces from your old renamed folder.

## Key components

- **CLAUDE.md**: general instructions applicable in every session. Includes stance, programming language and style choices, MCP-agent debugging tips, and devops tips (commits, GitHub etiquette). If you use this, customize it extensively to your own preferences.

- **[rules/](rules)**: focused guidance files that the harness auto-loads into every session, exactly like CLAUDE.md (they must live in `~/.claude/rules/` for this to happen — no `@import` is needed, but the behavior is a harness convention). Splitting these out of CLAUDE.md keeps each topic individually addressable, so a skill can cite it by path and other rules can cross-reference it with `[[name]]` links. Current rules cover code-comment discipline, waiting reliably on background jobs, and Julia-specific correctness (generic indexing, `@inbounds`).

- **[hooks/](hooks)**: scripts invoked by the harness around tool calls. For example, `no-plan-comments.py` runs after every edit and reminds the agent if planning/history scaffolding has leaked into code comments, and `no-self-matching-pgrep.py` blocks `pgrep -f`/`pkill -f` patterns that would match the agent's own shell (so a wait loop on them could never finish). Hooks are *registered* in `~/.claude/settings.json`, which is git-ignored here to avoid conflicts with user customizations. The durable, shareable registration is committed instead as [settings.example.json](settings.example.json) — copy its `hooks`/`permissions` blocks into your own `~/.claude/settings.json` (adjusting paths; `$HOME` is expanded by the shell that runs the hook).

- a collection of [skills](https://claude.com/docs/skills/overview) in [skills/](skills)

- a few code fragments in [julia-code/](julia-code) and [subagents](https://code.claude.com/docs/en/sub-agents) (in [agents](agents)) that harvest data used by the main agent

### Skills

#### Tools for doing science

- `/new-analysis-plan` and `/new-analysis-implement`: think of these as "Plan mode for long-running projects" (days, weeks, months). These break up a large project into chunks, maintaining state across chunks through an explicit handoff file format.
- `/write-methods`: while this might be used to generate the methods section for a paper, its intended purpose is to help the user become clearer on the details of an analysis performed with an agent. Usage example: `> /write-methods, focusing on the selection rules you used to ...` Installing [pandoc](https://pandoc.org/) and one or more backends (e.g., Word, LaTeX, etc.) is highly recommended. 
- `/manuscript-benchmarks`: design, build, and rerun the benchmark suite for a paper introducing a new computational method. It assumes the benchmarks will be rerun many times as the method changes. It records provenance for every result without ever blocking a run, keeps a cheap tier for quick iteration, and draws figures and generates manuscript numbers that update with each rerun.
- `/writing-prose`: style guide when drafting human-readable prose. While this skill helps, agents "think" very differently from humans, and their prose still needs a lot of manual polishing or outright replacement.
- `/writing-manuscripts`: a few extra writing tips when tasking an agent to draft a section of a manuscript. Counterpoint: manuscripts should be written by humans, for humans. You may be better off drafting grants and manuscripts from scratch on your own.
- `/polish-manuscripts`: consistency checks on a manuscript.

#### Tools for coding and package maintenance

These are targeted at Julia package development; if you're not a Julia user, they are either of no value or should only be used as inspiration.

Required packages (installed in your *global* environment):
- [Revise](https://github.com/timholy/Revise.jl)
- [TestEnv](https://github.com/JuliaTesting/TestEnv.jl)
- [BenchmarkTools](https://github.com/JuliaCI/BenchmarkTools.jl) and [Flamegraphs](https://github.com/timholy/FlameGraphs.jl) if you use the `/profile-performance` skill

Interactive tools:

- `/profile-performance`: teach an agent in the running session the finer points of performance analysis
- `/graphical-display`: choose an interactive window or headless output before loading a plotting/GUI backend (mostly agent-triggered)

Focused maintenance tools:

- `/fix-issue`: resolve an issue reported on the issue-tracker
- `/update-compat`: used when a dependency releases a new breaking version
- `/registry-versions`: list the registered versions of a package (via Pkg's registry API)
- `/freshen-docstrings`: polish the "docstrings" for methods, types, and constants in a package
- `/freshen-docs`: polish the README and/or [Documenter](https://documenter.juliadocs.org/stable/) documentation
- `/plain-prose`: rewrite docstrings, comments, and docs in plain language that describes what the code does now, removing history, planning narrative, and jargon
- `/freshen-coverage`: improve [test-coverage](https://en.wikipedia.org/wiki/Code_coverage)
- `/freshen-aqua`: add [Aqua](https://github.com/JuliaTesting/Aqua.jl) tests to a package (enforce certain mechanical aspects of "engineering quality")
- `/freshen-explicit-imports`: add [ExplicitImports](https://github.com/JuliaTesting/ExplicitImports.jl) as a test-dependency (more "engineering quality")
- `/freshen-generic-axes`: improve code that indexes arrays to use generic machinery rather than assume `1:n` indexing
- `/freshen-runic`: use [Runic](https://github.com/fredrikekre/Runic.jl) for auto-formatting without borking your `git-blame`
- `/freshen-gitignore`: add missing common items to the `.gitignore`
- `/limit-struct-mutability`: make `mutable struct`s immutable or add `const` annotations to specific fields

Code review: I have *three* separate reviewing agents, plus a common `/review-implement` for carrying out the agreed changes in a series of chunks (much like the "Tools for doing science" above). Here are the different reviewing agents:

- `/review-design`: review the conceptual design of a package: its scope and identity, level of abstraction, and composability. Scales to large packages because it uses a subagent to extract the essentials of the source code.
- `/review-api`: aligns the package API to the [Julia style guide](https://docs.julialang.org/en/v1/manual/style-guide/). Scales to large packages because it uses a subagent to extract the essentials of the source code.
- `/review-integration`: detailed source-level review of the entire package, including tests and documentation. Only for packages small enough to be read in their entirety without filling the context window.

The plan-file schema and interview questions these four skills share live in [skills/review-common/](skills/review-common), which is a reference directory rather than a skill.

If I'm modernizing a package, I will typically run *all three* of these agents sequentially, implementing the changes for each before conducting the next review. I typically use the order in which they are described above. This tends to do easy/important cleanup early so that later review steps focus on polishing a package whose main components are well-shaped.

One overall orchestrator:
- `/freshen-package`: runs the whole gamut, in a sensible order

This repository has evolved many times since inception and is likely to undergo continuous evolution.
