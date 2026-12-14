# Does a regenerative edit act on the outcome or on what selects it?

**Result.** A single stochastic rule acting on the binary outcome of ordinary regeneration cannot reproduce the published cohort rates. For the cryptic group its minimum predicted double-head rate is 14.83% using the conservative main-text counts. The observed rate is 1%. This is a retrospective test of a stochastic extension of section 10. It constrains explanations for selecting a regenerative target. It does not demonstrate autonomous goal creation.

## Provenance and prior work

[Durant et al., Biophysical Journal (2017)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5443973/) already reported the cryptic state, its response to the intervention, stable resetting and a three-state transition diagram. See Figs 1, 4 and 5 and [supplement S1, S3 and S6](https://pmc-oa-opendata.s3.amazonaws.com/PMC5443973.1/mmc1.pdf). [Subsequent computational work](https://pmc.ncbi.nlm.nih.gov/articles/PMC11450330/) already models the stochastic anatomy. The proposed contribution here is the cross-cohort exclusion inequality and a quantitative lower bound on how differently a binary model would have to act. I did not find this particular test in a targeted search. That is not proof of publication priority.

The main percentages were visible before the precise test was derived. PLAN.md records the initial formulation and the subsequent supplement check. No prospective registration, individual observations, or independent replication. All values below refer to aggregate regeneration outcomes. C denotes the cryptic history, D the established double-head history. The edit refers to the published SCH condition.

| History | Ordinary double-head outcome | Edited double-head outcome |
|---|---|---|
| C | 23% of 155, compatible with 35 or 36 | 1% of 100, compatible with 1 |
| D | 100 of 100 | 34% of 102 reported reset to one head, implying 67 double-head outcomes under binary scoring |

Counts assume nearest whole percent and complete binary outcomes. The 34% endpoint is described as persistent. Comparing its complement as a double-head probability assumes compatible scoring windows and no omitted third outcome. The supplement's S1D plot labels the reset bar 35, while its caption and the article report 34%. Reading 35 as a percentage gives 66 remaining rather than 67. This sensitivity is included. The main calculation never uses the disputed initial treatment cohort size.

## Derivation

Let p and t be ordinary double-head probabilities for C and D, and q and r their respective edited probabilities. Imagine the ordinary binary outcome is the only information available to a common stochastic edit. Let a be its probability of producing two heads given a two-head input, and b the corresponding probability given a one-head input. This hypothesis demands

    q = p a + (1−p)b,       r = t a + (1−t)b,       0 ≤ a,b ≤ 1.

These are across-cohort constraints. No individual's unobserved counterfactual is measured. The earlier plan used a baseline ordering. We can remove that assumption. Since r ≤ max(a,b) and q ≥ min(p,1−p) max(a,b),

    q ≥ min(p,1−p) r.

This is sharp if t is free, and at the observed t = 1 with p ≤ 1/2, by setting a = r and b = 0. Thus even arbitrarily allowing some ordinary single heads to become double heads cannot fix the shortfall. At p = 35/155 and r = 67/102, the gap is 13.83 percentage points. With 36/155 the floor rises to 15.26%.

Now allow separate channels for C and D and define δ = max(|a_C − a_D|, |b_C − b_D|). Since max(a_C,b_C) ≥ r − δ, for w = min(p,1−p) > 0,

    δ ≥ max(0, r − q/w).

At the conservative main-text rates this lower bound is **61.26 percentage points**. It is attainable there with both b values zero, a_D = r and a_C = q/p. This is a distance between fitted response rules. It is neither a proportion of animals changing their minds nor a direct observation of a hidden state.

## Uncertainty and failure modes

The script inverts exact binomial tails, allocating 0.05/4 to lower and upper p, lower r and upper q. The union bound gives simultaneous coverage of at least 95% under binomial sampling within each cohort, without needing independence between cohorts. Apply the inequalities to the worst endpoints. For 35/155 and 67/102 the lower bound for w is 0.15475, lower r is 0.54232, and upper q is 0.06212. The gap lower bound is 2.18 percentage points and the δ lower bound is 14.09 points. Even with 66/102 the corresponding limits are 2.02 and 13.08 points. The conservative 99% gap bound includes zero. These are nominal model-based limits for a fixed contrast, with no correction for choosing the contrast after seeing results.

The authors pooled technical replicates. Batch or shared-lineage dependence could invalidate binomial sampling and cannot be estimated from these totals. Water, vehicle, scoring time, selection and anatomical history may differ between groups. The model assumes comparable populations within each history across conditions. If all three main rates could shift adversarially by 7.66 percentage points each, the point-estimate contradiction could disappear. This follows by solving (p−s)(r−s) = q+s. This sensitivity calculation is separate from sampling uncertainty.

**Supplement check.** Before reading S3, the threshold q/r was about 1.52%. Its caption gives a later rate of 27% of 30 (8/30), but its schematic labels 23% (7/30 if the same n). Both exceed the threshold. This is a directional check only. Substituting this small cohort gives a simultaneous 95% gap lower bound below zero under either reading. Do not pool rounds. The initial plan's threshold treats the edited rates as fixed. The script prints that conditional tail separately, not as a test of the full null.

## What survives the test?

A shared shift in a continuous underlying propensity can fit. Multiply ordinary odds by 0.03463, inferred from C. A D baseline of 98.22% then maps to 65.69%. At that baseline the chance of observing 100/100 is about 16.65%. This is a constructive counterexample to a claim that two distinct biological mechanisms are required. A common nonlinear rule on probabilities is more expressive than a common channel acting on realized binary labels. Even a single continuous latent variable is plausible. The results do not locate when in time the edit acts.

**Prediction for independent data.** Freeze that odds multiplier. In a matched cohort with ordinary double-head probability 0.50, this model predicts an edited rate near 3.35%. A shared binary remapper constrained by the established D rate would require at least 32.84%. These are conditional point predictions. Do not substitute a synthetic mixture of C and D for a homogeneous intermediate cohort. The nonlinear mapping need not commute with mixing. Independent, batch-resolved outcomes are needed to test transfer.

## Reproduction

Run python3 analyze.py in this directory with Python 3.10 or later. It enumerates integer counts from counts.csv, inverts binomial tails, checks the inequality on 15,625 grid points, and computes the alternatives and sensitivities. See results.txt. Download the original source snapshots separately. They are PMC5443973.1.txt and mmc1.pdf from https://pmc-oa-opendata.s3.amazonaws.com/PMC5443973.1/ with SHA-256 values in sources.sha256. The script uses only the standard library.

To verify the inputs in a fresh directory, download [the article text](https://pmc-oa-opendata.s3.amazonaws.com/PMC5443973.1/PMC5443973.1.txt) and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC5443973.1/mmc1.pdf) under their original names and run `sha256sum -c /path/to/sources.sha256` there. The CSV is a manual transcription. The analysis requires no network access.

## Verification audit

The main article and supplement matched fresh downloads byte for byte. The paper's scoring section reports excluding 2.1% eyeless radial forms. It does not give a separate exclusion rate for each cohort here. Interpret the comparison conditional on binary scoring. In particular, 67/102 is reconstructed from the single-head percentage, not an independently reported double-head count. Using the plot alternative of 66/102 and 35/155 lowers the point floor to 14.61%. Figure S3 supplies a later-round comparison, not an independent dataset.

**Second test.** The original fixed-threshold S3 tail treats two estimates as known. To propagate their sampling variation, audit.py performs a separate finite-sample test. This test was chosen after reviewing the outcomes. It assumes independent binomial samples within and across the three groups in each comparison. Its nominal p-values do not account for exploratory selection or shared batches.

Under the common channel hypothesis, at least one of q ≥ pr and q ≥ (1−p)r must hold. For the first component, imagine uniformly matching the smaller ordinary-C and edited-D samples to distinct observations from the larger. The product of each pair of binary indicators is Bernoulli with probability pr. Products across disjoint pairs are independent under the sampling assumption. Compare successes among these products to edited C with a one-sided Fisher test. Under the component null, the equal-rate hypergeometric upper tail is conservative. Conditional on aggregate counts, the number of matched successes is hypergeometric with population size of the larger sample, successes of the larger sample, and draws equal to successes of the smaller. The code integrates over all such matchings exactly using rational arithmetic. No individual records are inferred.

For random matching p-value P, return min(1, 2 E[P | counts]). To see why, on an event A where the conditional mean is at most α/2, E[P 1_A] ≤ α Pr(A)/2. Superuniformity gives E[P 1_A] ≥ ∫ from 0 to Pr(A) of (Pr(A)−t) dt = Pr(A)²/2. Thus Pr(A) ≤ α. Repeat after complementing the ordinary-C indicator and use the larger of the two p-values since the null is a union.

Across rounding and plot alternatives the resulting conservative p-values are at most 0.00168 for the main comparison and 0.03674 for the S3 substitution. These comparisons reuse edited groups. The second test does not supersede the first interval calculation, which uses weaker cross-group assumptions. The later round was predicted directionally after reading the qualitative finding. Neither comparison is a prospective replication.

Run python3 audit.py and compare with audit.txt. Exact enumeration checks calibration for both sample-size orderings at 25 boundary probability pairs each. The novelty claim concerns the application of the channel constraint and distance bound to these data. The underlying probability tools, prior discovery of cryptic anatomy, and general idea of bistability are established. See also [Bistability of somatic pattern memories](https://pmc.ncbi.nlm.nih.gov/articles/PMC7935058/). A targeted literature check did not establish priority.
