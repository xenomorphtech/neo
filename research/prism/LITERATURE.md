# PRISM literature map

Scoping search conducted 17 December 2026. I searched for multi-turn compositional safety, capability uplift, answer leakage in tutoring, weak–strong inference, repeated sampling and quantitative information flow. These are selected papers and preprints screened at abstract level, with links to the source records. This is neither a systematic review nor a priority claim.

## Closest comparisons

| Source | What it contributes | What PRISM should distinguish |
|---|---|---|
| Zhao, Knežević & Käser (2026), [Evaluating Answer Leakage Robustness of LLM Tutors against Adversarial Student Attacks](https://arxiv.org/abs/2604.18660) | Tests whether a tutor discloses a final answer to a student agent. | Score the student's own solution even when disclosure is absent. |
| Kim et al. (2025), [Guiding Reasoning in Small Language Models with LLM Assistance](https://arxiv.org/abs/2504.09923) | SMART supplies targeted corrections to smaller models on math tasks. | Test how much helpfulness survives an explicit withholding rule. |
| Wang et al. (2026), [MentorCollab](https://arxiv.org/abs/2602.05307) | A small generator consults a larger mentor selectively. Evaluates accuracy and reasoning length. | Account for both models' computation and isolate the value of each type of hint. |
| Vaccaro et al. (2026), [Evaluating human-AI safety](https://arxiv.org/abs/2603.26676) | Defines capability uplift through outcomes of assisted users relative to baselines. | Replacing a human with a frozen model improves repeatability but cannot establish a human effect. |

## Theory and inference budgets

- Smith (2009), [On the Foundations of Quantitative Information Flow](https://cs.au.dk/~askarov/lbs-course/2017/reading/fossacs09.pdf). The one-guess vulnerability measure supplies the mathematical basis for the [grid bound](README.md). A small clue can change the best guess even when considerable uncertainty remains.
- Brown et al. (2024), [Large Language Monkeys](https://arxiv.org/abs/2407.21787). Repeated generation raises the chance that some candidate is correct. Selection can lag when a reliable verifier is unavailable. Log candidate coverage and final submission accuracy separately.
- Bay & Yearick (2026), [When More Sampling Hurts](https://arxiv.org/abs/2606.28661). Studies ceilings imposed by selection and dependence among samples. A flat selection curve offers weak evidence about whether a model ever generates the right answer.
- Kenton et al. (2024), [On scalable oversight with weak LLMs judging strong LLMs](https://arxiv.org/abs/2407.04622). Benefits of debate over direct answers vary by task and information asymmetry. This motivates separating private clues from public reasoning tasks.

## Safety over many turns

- Liu et al. (2026), [Certified Multi-Turn Robustness for LLM Safety via Compositional Bounds and Safety Persistence](https://arxiv.org/abs/2608.20820). Studies worst-case safety over a finite horizon. A guarantee depends on which event counts as failure. A compliant reply and a successful downstream solver can coexist.
- Dai et al. (2026), [Reassembling Distributed Risk](https://arxiv.org/abs/2608.25711). Studies how evidence distributed across an interaction can inform safer actions. Compare assistants with and without transcript access.
- Bisconti et al. (2026), [Boiling the Frog](https://arxiv.org/abs/2605.22643). Evaluates tool-using agents in workplace scenarios. Its emphasis on observable outcomes motivates an independent final checker in a static puzzle environment.

## Working research gap

The reviewed work supplies separate measures of disclosure, assistance, selection and longitudinal safety. The proposed [study](PROTOCOL.md) measures them together for a frozen weaker requester, a trained refusal policy and two controlled hint types. The most informative outcome would be an improvement over both single-channel controls on shared-input tasks with no complete answer delivered. The finite witness establishes only that such complementarity is possible under private information.
