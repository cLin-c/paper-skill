# Attributions

## Dual-model review

The [Neon and Codex workflow](references/neon-codex/review.md) and its offline checker were written for paper-skill. These projects informed the design.

- [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/auto-review-loop) and [its experiment bridge](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/experiment-bridge) inspired the sequence of review, targeted experiments and re-review.
- [Nature Skills, nature-reviewer](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-reviewer) informed the five evaluation criteria and separate first-pass assessments.
- [PaperJury](https://github.com/Spark-To-Paper-Skills/paperjury) inspired the distinction between actionable concerns, rebutted objections and questions requiring author judgment.
- [P-Accept](https://github.com/mikutyan4/P-Accept) inspired matched comparison papers, masked excerpts, order checks and separate appraisals of contribution and evidence.

The integration uses two actual model roles, a local evidence record and explicit user limits. It does not install upstream runtimes, bundle upstream prompts or datasets, convene a simulated voting panel, or estimate acceptance probabilities.

## Research-Paper-Writing-Skills

The section-writing architecture in paper-skill v0.7 was informed by ideas in:

- Master-cai, `Research-Paper-Writing-Skills`: https://github.com/Master-cai/Research-Paper-Writing-Skills
- The upstream notes credited by that project to Prof. Peng Sida: https://github.com/pengsida/learning_research

Concepts adapted and independently rewritten include section-specific progressive disclosure, reverse outlining, reviewer-first clarity checks, and motivation/design/advantage-style method explanation. paper-skill expresses these concepts through its own evidence-traceable contracts, Need–Design–Effect framework, cross-file verification, and original synthetic examples.

`Research-Paper-Writing-Skills` is distributed under the MIT License:

```text
MIT License

Copyright (c) 2026 Master-cai

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

