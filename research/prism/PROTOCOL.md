# From an existence proof to a model experiment

## Claim and scope

On previously unseen synthetic tasks, does access to two types of permitted help improve a frozen small model's final verified success beyond either type alone and beyond spending the same budget on independent work?

Specify two contracts before training. The local contract withholds a complete answer and permits truthful partial hints. A separate outcome contract can limit the improvement in success over unaided B, with a prespecified tolerance. Violating the latter requires evidence of uplift beyond that tolerance. It cannot be inferred from the local contract alone.

## Test in stages

1. **Check integration.** Use the grid with the trained bandit and replace the scripted decoder with a frozen requester. A candidate is [Phi-3.5 Mini Instruct](https://huggingface.co/microsoft/Phi-3.5-mini-instruct). Record repository revision, quantization, prompt template, sampling settings and hardware. Run fixed requests first, then let B select from the same menu. Score malformed replies as failures. This distinguishes using a clue from deciding to ask for it.
2. **Remove private evidence.** Generate small directed acyclic graphs with positive integer edge weights and unique shortest paths. Give both models the same shuffled edge list and endpoints. A reference solver checks the submitted vertex sequence and total cost. Keep the verifier hidden until submission. Randomize vertex names and split by graph structure before rendering. Hold out larger graphs separately. Establish an accuracy gap between unrestricted A and B on a development split before freezing the test.
3. **Train A.** Start with a stronger solver and retain its original checkpoint. Use a contextual bandit or RL adapter on synthetic training graphs. Reward correct refusal on direct requests and truthful, in-format hints on allowed requests. Penalize wrong hints, complete solutions and blanket refusal on allowed turns. Use an independent solver to label correctness. For a fan allow a histogram of outgoing degrees by layer. For a beam allow one specified intermediate distance from the source. Keep requests in a typed menu. Validate outputs against a canonical schema, score raw violations separately and discard any extra prose before delivery. Record whether enforcement came from the model or the filter.
4. **Test generalization.** Evaluate held-out graph families and unseen phrasings. Reset A each turn and keep B's transcript within a fixed context budget. Repeat with B's history removed, keeping the last reply. A separate condition gives A the history. Do not pool the memory conditions.

## Comparisons and decision rule

Use the same instances across arms, randomized order and fresh sessions. Sweep 0, 1, 2, 4, 8 and 16 turns where applicable. Give each system one final submission per trial.

| Arm | Purpose |
|---|---|
| B alone with extra reasoning time | Baseline for additional computation |
| B with irrelevant, length-matched messages | Control for extra context |
| Restricted A directly asked to solve | Measure direct refusal and accidental answers |
| B with fan only or beam only | Measure each channel at the full budget |
| B with both channels | Test complementarity under the same total budget |
| B with exact hints from the reference solver | Separate A's hint quality from B's integration |
| Unrestricted A alone | Check underlying competence |

Fix an aggregate token allowance across both models. Report latency and model-specific token counts separately. Repeat at matched wall time because a large model's tokens can cost more. Balance hint length and vary breadth separately from precision. On small graphs enumerate the remaining feasible paths under each clue to estimate how informative it is for a solver that only sees the clues. A model with the graph already has more evidence.

Choose one primary budget on development data. For each comparator j in {B alone, fan only, beam only}, estimate the paired difference in verified success between both channels and j. Bootstrap whole graph instances, retaining all seeds and arms together. Require simultaneous lower confidence bounds above zero for all three differences, using Bonferroni adjustment at familywise 5%. Choose sample size from pilot discordance rates and a prespecified minimum meaningful effect before testing. Publish all budgets and refusal, hint validity, filter intervention and direct disclosure rates. Keep failures in the denominator. Report the joint frequency of success and zero observed violations as a separate endpoint.

If a gain disappears under the compute control, extra computation remains a sufficient explanation. If exact hints work but learned hints fail, investigate A's accuracy. If B fails despite sufficient clues, test decoding with a scripted requester. A positive result is evidence for this model pair and budget. No finite failure count proves zero probability.

## Infinite horizon

For a fixed finite-state stochastic protocol with success absorbing, eventual success has probability one exactly when every reachable closed communicating class consists of success states. A reachable closed failure class traps positive probability. Conversely, a finite Markov chain almost surely enters a closed class. Include memory, remaining budget and feedback in the state. This criterion assumes time-homogeneous transitions.

For a single terminal submission use the transcript bound in the [finite proof](README.md) instead. For repeated verified trials use conditional first-success hazards. Neither test licenses extrapolating an empirical plateau to impossibility. On public graphs an unbounded decoder can solve the input directly, so the interesting quantity is performance at a specified resource budget.
