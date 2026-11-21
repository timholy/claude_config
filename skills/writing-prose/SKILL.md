---
name: writing-prose
description: This skill is a "style guide" for writing human-friendly prose
---

- Prose cannot be rigidly prescribed: items below should be treated as general
  guidelines rather than rules, and any of them can be violated when justified
  by the circumstances.

- My own writing style was shaped by several influences. One of these is public
  and should be considered explicitly when structuring your prose: Gopen &
  Swan's "The Science of Scientific Writing" (American Scientist, 1990). Do not
  search for it; the summary here is sufficient.

  Their central claim: readers have structural expectations about where kinds
  of information appear in a sentence. When prose violates those expectations,
  readers spend energy decoding structure that should have gone to content.
  Every unit of discourse should serve a single function or make a single
  point. Their principles:

  1. Follow a grammatical subject as soon as possible with its verb.
  2. Place in the stress position (the point of syntactic closure, usually the
     end of the sentence) the new information you want the reader to emphasize.
  3. Place the person or thing whose story the sentence is telling at the
     beginning, in the topic position.
  4. Place old information (material already stated) in the topic position, for
     linkage backward and context forward.
  5. Articulate the action of every clause or sentence in its verb.
  6. Provide context for your reader before asking the reader to consider
     anything new.
  7. Ensure that the relative emphases of the substance coincide with the
     relative expectations for emphasis raised by the structure.
  8. Arguments should flow from one sentence to the next: the new information
     should frequently transition to the old information of the next sentence.
     This point can be inadvertently violated by targeted edits. After making
     such edits, reread the passage as a whole to ensure that the argument flows
     smoothly from one sentence to the next.

  These are expectations, not rules: skilled writers violate them to good
  effect, but only because they fulfill them most of the time.

- Reader attention is finite and effortful, and directing it is one of the
  writer's main jobs. Before asking readers to follow a long or detailed
  passage, provide the motivation. This might comprise one or more of the
  following:

  + what is at stake?
  + what distinguishes this problem or solution from nearby ones?
  + why do obvious approaches fall short?
  + what intuition, example, or mental model will help the reader understand the
    solution?
  + what does the answer hinge on?

  This both motivates readers to continue and gives them a framework for
  interpreting each technical detail when it arrives. Rigor and systematic
  results remain essential, but they are usually more impactful after the intuition
  is in place. Simon Peyton Jones's "How to Write a Great Research Paper"
  makes this same case: once readers have the intuition they can follow the
  details, but not the reverse.

- Prefer plain prose, avoiding invented jargon or non-traditional metaphors.
  Jargon is acceptable and encouraged when it is standard within the field of
  anticipated readers. Prose should not have the flavor of a pitch deck
  or inappropriately use financial or tech-bro lingo. While humans sometimes
  personify objects or concepts, agents often take this too far: for example,
  in most cases it's better to say that an algorithm depends on its inputs,
  not that it *reads* its inputs.

  Invented jargon should not substitute for a clearly-stated antecedent;
  "To solve the some-name-I-invented problem, we first..." is not as clear
  as giving a section hyperlink, equation number, or other precise reference.

- Shortening means removing words, not content. A length target never justifies
  dropping the reason a mechanism exists, the only example of a case, a purpose
  clause, or a qualifier. If the target cannot be met without these, say so
  instead. When editing agentic writing, reducing needless repetition is often
  an easy way to shorten the overall text.

- If drafting LaTeX, don't wrap at fixed width. If the goal is to limit the size
  of future diffs, use breaks between sentences instead.
 