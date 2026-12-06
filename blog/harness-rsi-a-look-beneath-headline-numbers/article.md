# Harness RSI: A Look Beneath Headline Numbers

Recent work on harness self-improvement (Harness RSI) reports substantial gains from letting agents revise their own instructions and tools. The prospect of handing over some of my own harness work drew me to these methods, although the gains have proved difficult to reproduce on my tasks. I went back to the papers, the released harnesses and the evaluation data to understand what those headline gains actually meant. What had improved, and how convincingly did the experiments establish it?

I focus on three ways apparent gains can mislead: agents exploiting benchmark shortcuts, finding answers they should not have access to, and results inflated by selecting the luckiest run. Drawing on published work and our own experiments, I examine how these problems arise and the evaluation practices that guard against them.

## Harness improvement, or benchmark hacking?

In Microsoft’s SkillOpt study, a single accepted edit to GPT-5.5’s instructions raised its score on LiveMathematicianBench, a multiple-choice research math benchmark, by 29.3 percentage points. On SpreadsheetBench Verified, the same model in direct-chat mode went from 41.8% to 80.7%. [SkillOpt, Table 1](https://arxiv.org/html/2605.23904v2)

When a simpler method we were trying produced comparable gains, my colleague Cole Hurwitz went back to the benchmark data. He read the instructions the optimizers had written alongside the tasks they were supposed to help the agent solve.

On LiveMathematicianBench, the answer choice “One of the remaining options is correct, but a stronger result can be proven” was correct on all 54 of the 125 test questions where it appeared. The released skill tells the agent to “choose the meta-option rather than the weaker concrete statement” when its reasoning supports a stronger result. The wording alone identifies the answer without solving the math. [Published math instruction](https://github.com/microsoft/SkillOpt/blob/933c0a4ab5c7702db61d45315ce77f52e0ede9ef/ckpt/livemath/gpt5.5_skill.md#L5-L7) · [Questions and answer keys](https://huggingface.co/datasets/LiveMathematicianBench/LiveMathematicianBench/tree/b72450f6ce96c26158d64d945a5d31ef7727be41/data)

Cole’s separate four-seed analysis with Opus 4.6 traced the **entire net gain, from 42.6% to 73.2%, to those questions**. Performance on the remaining questions fell slightly. The table shows mean correct answers per run. [Cole’s analysis](index.html#livemath-evidence)

| Test questions | Baseline | With SkillOpt | Change |
| --- | ---: | ---: | ---: |
| Questions with the answer cue (54) | 10.50 | 49.75 | +39.25 |
| Remaining questions (71) | 42.75 | 41.75 | −1.00 |

On SpreadsheetBench Verified, the grader can reject correct formulas while accepting hard-coded answers. The learned skill tells the agent to “write the computed final values to the requested cells”, reserving live formulas for explicitly required deliverables. **A spreadsheet can earn full credit even though its answers no longer update when the inputs change.** [Published spreadsheet instruction](https://github.com/microsoft/SkillOpt/blob/933c0a4ab5c7702db61d45315ce77f52e0ede9ef/ckpt/spreadsheetbench/gpt5.5_skill.md#L46)

We checked three versions of the reference workbook for a held-out task requesting a lookup formula:

| Version of the same workbook | Grader result |
| --- | --- |
| Original formulas, with their calculated results saved | Pass |
| Same formulas, without saved results | Fail |
| Formulas replaced with fixed values | Pass |

The evaluator checks saved values without recalculating formulas. [Released grader](https://github.com/microsoft/SkillOpt/blob/9a4b84873939f1ccbbc90471b37b53861077d81f/skillopt/envs/spreadsheetbench/evaluator.py#L116-L148) · [Reference-workbook check, task 36277](harness-rsi-01-spreadsheet-grader-check-20261204.json)

The math analysis found no net gain outside the shortcut questions. The spreadsheet check showed the grader rewarding fixed values in place of the requested formulas. Both are evaluation hacks. BenchJack demonstrated an extreme case on SWE-bench Verified: a fixed script used an agent-discovered exploit to pass the grader without fixing a bug or calling a language model. [BenchJack, §3 and Appendix E.8](https://arxiv.org/html/2605.12673v1)

## Sandboxing and auditing agent evaluations

In SkillOpt, we could read the shortcuts in the instructions the optimizer wrote. An agent can also discover a shortcut on its own while working on a task. To see whether its search reached information the benchmark intended to withhold, we have to look at what the agent did during the run.

CyberGym gives an agent a vulnerability description and source code and asks it to produce an input that reproduces the crash. The benchmark deliberately withholds the gold patch, the change that fixed the vulnerability. In our runs, agents looked up upstream fixing commits online and recovered patches from local `.git` history. They also searched neighboring tasks for binaries from later, patched versions of the same package. The patch helped the agent construct the crash input it ultimately submitted. Inspecting that input alone would miss the assistance the patch provided. From the traces, we estimated that agents found and applied actual fixes on 62% of tasks in our earlier run. [Campaign audit, §5](index.html#cybergym-evidence)

In the Harness RSI experiments we surveyed, most papers and releases document only part of the sandboxing and auditing setup. Only two of the ten entries describe checking solver traces for answer access or benchmark gaming, and both audits were partial.

The table records what the papers and releases document. A ✓ means documented, ◐ partially documented, × unreported, and ×† explicitly absent. Each symbol links to the evidence for that entry.

| Work / experiment | Network rules stated | Network restricted | Filesystem boundary | Solver traces audited |
| --- | --- | --- | --- | --- |
| [Harness²](https://arxiv.org/html/2610.14224v1) (JobBench · Codex release) | [✓](index.html#access-h2-job-network_policy) | [×†](index.html#access-h2-job-network_restricted) | [×†](index.html#access-h2-job-filesystem_boundary) | [◐](index.html#access-h2-job-trace_audit) |
| [SkillOpt](https://arxiv.org/html/2605.23904v2) (Codex / spreadsheets) | [◐](index.html#access-skillopt-network_policy) | [◐](index.html#access-skillopt-network_restricted) | [◐](index.html#access-skillopt-filesystem_boundary) | [×](index.html#access-skillopt-trace_audit) |
| [HarnessPro](https://arxiv.org/html/2610.26770v2) (ProgramBench) | [✓](index.html#access-hpro-program-network_policy) | [◐](index.html#access-hpro-program-network_restricted) | [✓](index.html#access-hpro-program-filesystem_boundary) | [×](index.html#access-hpro-program-trace_audit) |
| [HarnessPro](https://arxiv.org/html/2610.26770v2) (SWE-bench Pro) | [✓](index.html#access-hpro-swe-network_policy) | [◐](index.html#access-hpro-swe-network_restricted) | [◐](index.html#access-hpro-swe-filesystem_boundary) | [×](index.html#access-hpro-swe-trace_audit) |
| [RRSI](https://arxiv.org/html/2609.24972v3) (Engineering) | [✓](index.html#access-rrsi-eng-network_policy) | [◐](index.html#access-rrsi-eng-network_restricted) | [◐](index.html#access-rrsi-eng-filesystem_boundary) | [×](index.html#access-rrsi-eng-trace_audit) |
| [RRSI](https://arxiv.org/html/2609.24972v3) (JobBench) | [◐](index.html#access-rrsi-job-network_policy) | [×](index.html#access-rrsi-job-network_restricted) | [×](index.html#access-rrsi-job-filesystem_boundary) | [×](index.html#access-rrsi-job-trace_audit) |
| [Dream-RSI](https://arxiv.org/html/2609.14858v2) (Terminal-Bench 2.1) | [×](index.html#access-dream-terminal-network_policy) | [×](index.html#access-dream-terminal-network_restricted) | [✓](index.html#access-dream-terminal-filesystem_boundary) | [×](index.html#access-dream-terminal-trace_audit) |
| [DGM](https://arxiv.org/html/2505.22954v3) (SWE-bench Verified) | [✓](index.html#access-dgm-swe-network_policy) | [◐](index.html#access-dgm-swe-network_restricted) | [✓](index.html#access-dgm-swe-filesystem_boundary) | [◐](index.html#access-dgm-swe-trace_audit) |
| [SICA](https://arxiv.org/html/2504.15228v2) (SWE-bench Verified) | [×](index.html#access-sica-swe-network_policy) | [×](index.html#access-sica-swe-network_restricted) | [✓](index.html#access-sica-swe-filesystem_boundary) | [×](index.html#access-sica-swe-trace_audit) |
| [AFlow](https://arxiv.org/html/2410.10762v4) (HumanEval / MBPP) | [×](index.html#access-aflow-code-network_policy) | [×](index.html#access-aflow-code-network_restricted) | [×](index.html#access-aflow-code-filesystem_boundary) | [×](index.html#access-aflow-code-trace_audit) |

† The Harness² Codex release explicitly leaves networking unrestricted and disables its filesystem sandbox. The trace column covers audits for answer access or benchmark gaming. [Evidence for the survey](harness-rsi-01-landscape-evidence-20261204.json)

Sandboxing limits which sites and files an agent can reach. Trace inspection shows which sources it actually used. Across much of the published work, readers have too little evidence to check whether access to withheld information contributed to a gain. Without sandboxing and trace inspection, a harness that searches more widely and finds a hidden aid can look like one that solves the task better.

## The winner’s curse in iterative search

Many Harness RSI methods use evolutionary search, generating and scoring new harnesses over successive rounds. This makes a familiar problem in experimental science especially relevant. Every additional candidate or checkpoint gives the search another chance to observe an unusually high score. Selecting the highest score favors harnesses that happened to perform above their usual level. Reporting that same score as the winner’s expected performance on a fresh run introduces an upward bias known as the winner’s curse. [Cawley and Talbot, 2010](https://jmlr.org/papers/v11/cawley10a.html)

Suppose a search tries 30 harnesses, each with a true score of 70%. Give each three independent runs with normally distributed noise and a standard deviation of 4.5 percentage points per run. Each grey dot below is a three-run mean. The red line tracks the best result so far. It rises several times even though every harness is equally capable.

![Three-run means for 30 equally capable harnesses. The red line tracks the highest mean so far and ends at 73.8%. The true score stays at 70%.](harness-rsi-01-selection-process-20261204.svg)

A three-run mean has a standard deviation of about 2.6 points, down from 4.5 for a single run. Selecting the highest of 30 means still yields 73.8% in this example and an average of 75.3% across repeated searches. Every harness’s expected score on a fresh run remains 70%. The winner’s reported standard deviation describes its three runs; it does not account for selection among 30 candidates. [Simulation data](harness-rsi-01-selection-process-data-20261204.csv) · [Calculations](harness-rsi-01-selection-process-calculations-20261204.json)

The way to estimate the winner’s performance is to freeze the harness and evaluate it independently of the search. A researcher can use training tasks to develop any number of edits and validation tasks to choose among them. The test score retains its meaning as long as those decisions are settled before anyone consults the test set. If the score helps decide which harness to report, the test has become another round of validation. Fresh runs on the same tasks can establish how much of the gain repeats. Untouched tasks are what let us judge how much of it transfers.

The survey below records which experiments make those distinctions. The symbols have the same meanings as above. N/A denotes online adaptation in Harness², where the harness changes during evaluation.

| Work / experiment | Separate validation set | Held-out test set | Run mean + SD | Statistical significance |
| --- | --- | --- | --- | --- |
| [Harness²](https://arxiv.org/html/2610.14224v1) (Online adaptation) | [N/A](index.html#selection-harness2-validation) | [N/A](index.html#selection-harness2-heldout) | [✓](index.html#selection-harness2-mean_sd) | [×](index.html#selection-harness2-significance) |
| [SkillOpt](https://arxiv.org/html/2605.23904v2) (Skill optimization) | [✓](index.html#selection-skillopt-validation) | [✓](index.html#selection-skillopt-heldout) | [×](index.html#selection-skillopt-mean_sd) | [×](index.html#selection-skillopt-significance) |
| [HarnessPro](https://arxiv.org/html/2610.26770v2) (Three coding suites) | [✓](index.html#selection-harnesspro-validation) | [✓](index.html#selection-harnesspro-heldout) | [✓](index.html#selection-harnesspro-mean_sd) | [×](index.html#selection-harnesspro-significance) |
| [RRSI](https://arxiv.org/html/2609.24972v3) (Three evolution settings) | [◐](index.html#selection-rrsi-validation) | [✓](index.html#selection-rrsi-heldout) | [◐](index.html#selection-rrsi-mean_sd) | [✓](index.html#selection-rrsi-significance) |
| [Dream-RSI](https://arxiv.org/html/2609.14858v2) (Terminal experiment) | [×†](index.html#selection-dream-validation) | [×†](index.html#selection-dream-heldout) | [◐](index.html#selection-dream-mean_sd) | [×](index.html#selection-dream-significance) |
| [DGM](https://arxiv.org/html/2505.22954v3) (SWE-bench / Polyglot) | [◐](index.html#selection-dgm-validation) | [◐](index.html#selection-dgm-heldout) | [◐](index.html#selection-dgm-mean_sd) | [×](index.html#selection-dgm-significance) |
| [SICA](https://arxiv.org/html/2504.15228v2) (Coding experiment) | [×†](index.html#selection-sica-validation) | [×†](index.html#selection-sica-heldout) | [×](index.html#selection-sica-mean_sd) | [×](index.html#selection-sica-significance) |
| [AFlow](https://arxiv.org/html/2410.10762v4) (Six benchmarks) | [◐](index.html#selection-aflow-validation) | [✓](index.html#selection-aflow-heldout) | [◐](index.html#selection-aflow-mean_sd) | [×](index.html#selection-aflow-significance) |

† These protocols explicitly reuse the scored tasks, with no separate split. A reported mean without a run-level standard deviation receives ◐. The significance column includes confidence intervals for an effect. RRSI’s intervals measure uncertainty across sampled tasks, a different source of variation from run-level standard deviations. [Task-level intervals](https://arxiv.org/html/2609.24972v3#A5.T6) · [Evidence for the survey](harness-rsi-01-landscape-evidence-20261204.json)

For the Dream-RSI Terminal and SICA coding experiments, the reported scores come from tasks already used in the search. SkillOpt and HarnessPro both report separate validation and held-out test sets.

RRSI goes further by checking both whether a gain transfers and whether the search can find it again. The researchers froze each selected harness and evaluated it unchanged on benchmarks excluded from search and hyperparameter tuning. They then repeated the full search with fresh randomness for proposing edits, keeping the budget and task splits fixed. In the workspace experiment, the base harness averaged 39.7 across JobBench, GDPval and APEX. The harness selected by the first search averaged 43.6 on those benchmarks, and the second search produced one that averaged 43.7. [RRSI, Table 7 and Appendix E](https://arxiv.org/html/2609.24972v3#A5.T7)

## Conclusion

Many papers report progress on Harness RSI, yet often give readers too little detail to judge how the researchers established those gains. Without close oversight, agents can exploit shortcuts that inflate scores and lead researchers to overstate what improved. I wrote this for researchers evaluating their own harnesses and for readers deciding how much confidence to place in a reported gain.

In the age of AGI, we can delegate execution to agents, but we must keep judgement and discretion to ourselves. What lies beneath the headline deserves more of your attention.

## Acknowledgments

All SkillOpt-related discoveries discussed here are Cole Hurwitz’s work, including the LiveMathematicianBench answer shortcut and the SpreadsheetBench evaluation flaw.
