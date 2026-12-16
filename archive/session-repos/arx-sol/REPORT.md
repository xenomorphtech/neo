# How the measured structure changes with round count

The executable reference uses a feedforward after each of its two round chains. M1 through M4 measure that full map. M5 follows the updates and schedule of the first chain. [Measured tables and controls](RESULTS.md)

## Affinity and dependency

At round 1 the reference has exactly 136 affine output bits, of which 128 are constant. At round 2 it has exactly six affine bits and zero constant bits. The random triples supply counterexamples for every rejected bit. The survivors at these two rounds have a structural proof. At round 1, output words 2, 3, 6 and 7 are fixed, and words 1 and 5 are translations of input word 0 by fixed modular offsets. At round 2, words 3 and 7 are such translations. For a translated word, an output bit is affine when its carry from the lower bits is constant or is one input bit. This accounts for every survivor. All bits have non-affinity witnesses at round 3 and every later tested round. Round 3 is the exact first round with zero affine and zero constant bits. The affinity classification saturates there and does not resolve the degree or strength of later nonlinearities.

Each individual dependency witness is exact. The witness counts are strictly below 2,048 before round 8 because some input words are unread. All 2,048 dependencies are witnessed at round 8 and at every later tested round, so round 8 is the exact first round with full word dependence. The binary matrix then has no remaining resolution for how strongly a bit depends on a word or how that dependence arises.

## Output-difference weights

The observed minimum is exactly zero through round 7 since a bit flip in an unread word leaves the output unchanged. The observed median is also exactly zero through round 3. By round 5 the refined median upper bound is already 96. At round 8 the refined min, median and max upper bounds are 87, 99 and 104. At round 24 they are 91, 100 and 105. Greedy refinement improves some differences at every tested round. At round 24 it improves exactly 17 of the 256 sampled minima while leaving their three aggregate summaries unchanged.

A positive entry bounds the true statistic from above by exhibiting concrete differences. The flat summaries after round 8 describe the reach of this search budget. Rare lighter differences can fall outside both the random starts and their explored neighborhoods.

## Linear-mask scan

The Walsh–Hadamard scan exhausts the 255 nonzero masks of the chosen eight-bit output projection. The full output has a 256-bit mask space. The projection matches the size in the requested single-mask null approximation, and the pooled null uses the same selection over all 64 input masks as the real scan.

At rounds 1–7 every drawn input mask uses an unread word, which makes each corresponding population correlation exactly zero. Their primary maxima therefore measure sample fluctuations. At rounds 8–12, where all 64 masks are eligible, the selected sample maxima range from 0.00379944 to 0.00448799. The synthetic pooled maximum has estimated mean 0.00407356 and estimated standard deviation 0.00022380. The single-input-mask leading approximation is 0.00325217, and the measured single-mask null mean is 0.00298482. Every held-out confirmation at rounds 8–12 is within one pointwise standard error of zero. The scan resolves no correlation in this family at those rounds. Its estimated standard errors describe the sampling precision of the statistic and the independent confirmation. Correlations outside the projection or input sample of masks remain unmeasured.

## Boolean trails

The beam keeps concrete, compatible pairs. Its score adds the local negative log probabilities for modular additions, `Ch` and `Maj` in a model with fresh independent gate operands. At each internal addition bit, a matching operand and carry flip pattern forces the next carry difference. Other patterns leave a fair carry choice under the local model. The code checks feasibility and counts those choices. The model scores are optimistic local estimates. The best score found is an upper bound on the minimum score of the model.

The exact model minimum is zero through round 8. A difference in the most significant bit of the last word read reaches the end of that round through additions with no differing internal carry. After round 8 the best found model score grows from 41 at round 9 to 2,957 at round 24. Those values describe the beam and the local model. In the real chain the same intermediate values feed multiple gates, so their joint probabilities require the shared operands.

The certified bound uses the addition of a fresh uniform message word. With the preceding words fixed, each forced choice of a fresh bit contributes one bit to a lower bound on the prefix's negative log probability. The bound sums these constraints conditional on earlier rounds. It is zero for every winning prefix in this run. Thus the large model scores and the certified probability bounds quantify different properties.

## Planted controls

Replacing `Ch` with XOR changes four M1 candidates at round 1 and three at round 2. These are exact differences between sampled masks. At round 3 both variants have exact zero counts by counterexample. The schedule plants first enter at round 17. At that round, the rotation plant cancels the two rotated terms and removes the influence of input word 1 bit 0 on `w[16]`. The XOR schedule confines the word 0 bit 0 probe to bit 0 and has exact zero addition cost at this node. The reference probe gives a witnessed carry into higher bits and a minimum modeled schedule score of three. The full-output M2 matrix is already full for all three schedule configurations. The targeted probes detect the defects where they enter.

The default run completed every requested measurement within the resource limits. M4 stops at round 12 as specified. [Measurements and timings](RESULTS.md)
