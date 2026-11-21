---
name: writing-manuscripts
disable-model-invocation: true
description: This skill is a "style guide" for contributing to publication-quality manuscripts
---

Before writing, read `~/.claude/skills/writing-prose/SKILL.md` and follow it; the items below add to it.

- When reporting results, use the appropriate tense: mathematical results *are*
  true, but experiments *were* performed in lab, on particular benchmarks, or on
  machines with specific roundoff characteristics. The more a result depends on
  arbitrary choices or factors that might not be exactly reproducible for all
  readers or in all circumstances, the greater the incentive to report in
  past-tense.

  State findings as what the measurements showed on the populations tested
  ("these measurements favored assembly when a coloring was cheap"), not as
  rules ("assembly is cheaper"). Write a universal only when a theorem or one
  can be reasonably confident that the finding generalizes beyond the tested
  examples. Guidance may recommend, but each recommendation carries the scope of
  its evidence.

- Avoid the temptation to describe every result, particularly numerical ones, in
  prose: figures or tables are generally the preferred format for most
  quantitative data. I once compared an agent-drafted Results section to a
  collection of 16 peer-reviewed manuscripts written without agentic assistance:
  agents had dumped about eight-fold more numbers into the Results section,
  turning it into an unreadable quagmire. A number belongs in the prose only if
  it materially supports what the reader should take away from the subsection. 

- Experiments should not exist merely to confirm a theorem ("Theorem 3.2
  checks out"); that is the job of proofs and package tests. Experiments earn
  their place by addressing what the theory cannot settle: how many iterations
  convergence takes in practice, how tight a bound is, how a method behaves on
  inputs outside a theorem's hypotheses.

- In single-author manuscripts, avoid the "authorial we." Other forms of "we"
  (author-reader, community, etc.) are acceptable.

- **Do not mix "prose work" with analysis or coding (reading or writing)**:
  experience shows that mixing them in a single session causes prose quality to
  drop off a cliff. Writing clear, human readable prose is difficult for agents
  and deserves full attention. When writing is blocked by questions that involve
  code or analysis, agents focused on writing tasks should delegate a subagent.
