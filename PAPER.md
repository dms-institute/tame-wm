# A Differential-Geometric Formalization of TAME: Intrinsic Problem-Space Metrics, Higher-Order Flows, and Four Preregistered Tests on Levin-Lab Benchmarks

**Author:** David Soussana — Dynamical Motif Systems Institute ([dmsinstitute.org](https://dmsinstitute.org))  
**Status:** Working Preprint Draft (2027-01-02) · Repository: [`DMSI/tame-wm`](https://git.dmsinstitute.org/DMSI/tame-wm) (GitHub mirror: [`dms-institute/tame-wm`](https://github.com/dms-institute/tame-wm))<br>
**Formal World Model:** `TAME_WM/` (machine-checked under WMFS; `ACCEPTED`, 45 definitions, 83 hypotheses, 65 observations)

---

## Abstract

Michael Levin's *Technological Approach to Mind Everywhere* (TAME; Levin, 2022) proposes that biological and synthetic systems across scales can be understood as goal-directed agents navigating non-spatial problem spaces (morphospace, physiological, transcriptional, and semantic spaces) via stress-driven competence and multiscale cognitive light cones. While TAME has generated productive experimental heuristics, critics note that its central constructs—problem spaces, stress, cognitive light cones, and multiscale integration—remain largely verbal rather than formal.

We present a WMFS-validated differential-geometric formalization of TAME (`TAME_WM`) grounded in dynamical flows on metric spaces and weighted graphs $(M, g)$, together with **four preregistered tests** run directly on published Levin-lab code and data:
1. **First- and second-order cognitive flows ($\Phi_1, \Phi_2$) & stress identifiability:** Reasoning and creativity are unified as a first-order stochastic flow $\Phi_1$ on $(M, g)$ combining local goal-directed drift with non-local integration-weighted exploration $P(c) \propto \exp(\beta \cdot I(c))$, while metacognition is formalized as a higher-order controller flow $\Phi_2$. Decomposing TAME "stress" into four competing geometric operators (S1 error gradient, S2a temperature, S2b run-and-tumble, S3 gated directed flow) separates all four cleanly in $(A, \beta)$ trajectory observables across 400 simulated cohorts ($d=20$).
2. **Test 1 — Intrinsic geodesics & delayed gratification (Zhang, Goldstein & Levin, 2023):** On the authors' published sorting cell classes ($n=100$, 100 reps), per-episode delayed gratification (DG) under `descents` (`0.37–0.57` bubble, `0.50–1.16` insertion) collapses to **identically `0`** under each cell type's **intrinsic Kendall geodesic**. Under selection sort's Cayley geodesic, ~45% of moves go backward regardless of frozen cells (`45.2%` vs. `45.0%`), indicating route inefficiency rather than obstacle-driven patience.
3. **Test 2 — Static structural RCD on GRNs (Biswas, Clawson & Levin, 2022; honest negative):** Across 35 BioModels gene regulatory networks (35/35 degrees reproduced), static structural RCD correlates with total memory ($\rho = 0.742$) but loses significance controlling for network size ($\rho_{|n} = 0.226, p \approx 0.20$; controlling for nodes and edges $\rho_{|n,e} = -0.001$; size alone $\rho = 0.918$).
4. **Test 3 — Chimeric algotype clustering as kinematic drift segregation (Zhang, Goldstein & Levin, 2023):** Across 400 chimeric runs ($n=100$, 100 reps × 4 pairs), taking a peak over ~2,500 swaps already produces **`+0.122`** peak excess clustering in an **identical-algotype `Bubble+Bubble` control** (extreme-value multiple-testing floor), leaving `+0.047` to `+0.079` true chimeric excess above control. Global-vs-local mixes undergo strong macroscopic spatial stratification along the array (`Selection+Insertion` $|r| = 0.493$, `Bubble+Selection` $|r| = 0.278$), whereas local-vs-local (`Bubble+Insertion`, $|r| = 0.082$ vs. `0.081` null) shows zero spatial stratification, and all clustering decays back to chance (`-0.009` to `+0.003`) at completion.
5. **Test 4 — Model-clustered dynamical integration in associative GRNs (Pigozzi, Goldstein & Levin, 2025):** Re-analyzing all 808 biological circuits across 19 BioModels (`final.txt`) vs. 1,888 random circuits (`final_random.txt`) with strict **model-level clustering** (19 independent BioModels) confirms that post-training recall (`test - relax`) robustly raises dynamical **`causation` in 19/19 BioModels** (`100%`, $p = 3.8\times 10^{-6}$) and **`emergence = synergy + causation` in 18/19 BioModels** (`94.7%`, $p = 7.6\times 10^{-5}$)—while exposing a striking **two-phase learning signature** (during `train`, `synergy` drops in 19/19 BioModels and `redundancy` surges in 19/19 BioModels before emergence rebounds at recall) and showing that biological GRNs beat random GRNs on synergy recovery (`rank-biserial +0.291`) and positive-emergence consistency (`87.7%` vs. `52.9%`) rather than raw circuit-median magnitude.

Together, these four preregistered tests establish three concrete mathematical constraints for TAME: **(a)** detour competence and chimeric clustering must be evaluated against intrinsic move-graph geodesics and identical-algotype trajectory-max controls; **(b)** chimeric clustering splits cleanly into kinematic spatial segregation vs. local swap dynamics; and **(c)** biological integration is **dynamical, state-dependent, and two-phase**, not static wiring density.

We also derive a threshold for collective reference selection and a criterion for retaining predictive information across edits. A separate retrospective comparison of planarian cohorts challenges a shared binary response rule. The comparison does not establish how the organism encodes a target.

---

## 1. Introduction

Levin (2022) introduced TAME to unify morphogenesis, physiological regulation, gene-network plasticity, and animal cognition under a common continuum of agency. Central to TAME is the claim that diverse substrates solve problems by navigating virtual state spaces toward target attractors despite perturbations, with higher-level "selves" emerging when lower-level parts integrate into a larger *cognitive light cone*.

To move TAME from conceptual vocabulary to falsifiable mathematics, two questions must be answered precisely:
1. **What geometric object is a TAME problem space, and what dynamical equations move a system through it?**
2. **When we commit to explicit definitions and preregister predictions on Levin-lab code and data, which claims hold up and which require revision?**

We encode every definition, translation record, rival hypothesis, and empirical observation in a machine-checked World Model Format Specification folder (`TAME_WM/`, verified `ACCEPTED` by `wmfs.py`), ensuring transparent provenance between Levin's published text and our mathematical formalizations.

---

## 2. Differential-Geometric Dictionary for TAME and Geometric Cognition

We model a problem space as a smooth Riemannian manifold $(M, g)$ or a weighted directed graph $(G, w)$ whose **intrinsic geodesic distance** $d_g(x, y)$ is the minimum transition, rewrite, or derivation cost achievable using the agent's own elementary moves (`option_space_smooth`, `option_space_graph` in `TAME_WM/definitions/formalization.jsonl`).

| TAME Construct (Levin, 2022) | Differential-Geometric Formalization (`TAME_WM`) |
|---|---|
| **Problem space** (morphospace, physiological, transcriptional, semantic) | Metric space / weighted graph $(M, g)$ with intrinsic move-cost metric $g$ |
| **Target morphology / homeostatic goal** | Attractor region $G \subset M$ (or target point in $D^2$ path space) |
| **Cognitive light cone** | Spatiotemporal reachability horizon over which the flow senses mismatch and steers trajectories toward $G$ |
| **Competency / obstacle navigation** | Geodesic-deviation radius: maximal perturbation off the geodesic from which the flow still converges to $G$ |
| **Stress** | Driving field decomposed into testable operators (S1 gradient, S2a temperature, S2b run-and-tumble, S3 gated drift) |
| **Reasoning + Creativity ($\Phi_1$)** | First-order flow moving active working-memory seeds $\{x_1, \dots, x_N\}$ via local drift + non-local integration-weighted jumps $P(c) \propto \exp(\beta \cdot I(c))$ |
| **Metacognition ($\Phi_2$)** | Second-order controller flow steering $\Phi_1$ (inverse temperature $\beta$, working-memory seed selection, frame/metric switching, stopping) |
| **Scaling of selves** | Integration-driven coarse-graining: coupling parts so joint flow achieves higher integration $I$ (and lower effective resistance) than uncoupled parts |

### 2.1 First-Order Flow ($\Phi_1$) and Higher-Order Metacognitive Flow ($\Phi_2$)

Given an active working-memory seed set $W_t = \{x_1, \dots, x_N\} \subset M$ (beam width $N$):
- **Local drift (reasoning):** Verified elementary steps along $-\nabla_g d_g(\cdot, G)$ that strictly decrease intrinsic distance to the target.
- **Non-local stochastic spreading (creativity):** When local drift stalls in a basin or obstacle, candidate bridging moves or new abstractions $c$ connecting distant regions of $M$ are filtered by a domain verifier (physical feasibility, formal proof checker, or held-out data) and sampled via Boltzmann weights:
  $$P(c) \propto \exp\big(\beta \cdot I(c)\big)$$
  where $I(c)$ is an operational integration measure. Accepting a verified bridge modifies $(M, g)$ itself (`deformation_metric` / `deformation_adjacency`), contracting distances across previously separated regions.
- **Second-order metacognitive flow ($\Phi_2$):** Acts on the space of $\Phi_1$-flows rather than directly on $M$. By observing trajectory stall rate, Hodge non-gradient circulation (`non_gradient_fraction`), verifier rejection patterns, and $\Delta I$, $\Phi_2$ dynamically tunes four control variables: (i) inverse temperature $\beta$ (exploit vs. explore), (ii) which $N$ seeds occupy working memory $W_t$, (iii) frame/assumption switching when a problem formulation itself fails, and (iv) compute allocation and stopping.

### 2.2 Candidate Operational Integration Measures $I(c)$

To prevent degenerate "novelty without utility" bridges (linking unrelated concepts) and static lattice artifacts, we specify four game-resistant, computable candidates for $I(c)$ matched to domain type:
1. **MDL derivation compression (formal / mathematical world models):**
   $$I_{\text{MDL}}(c) = \sum_{p \in \mathcal{P}} \big(L(p \mid G) - L(p \mid G \cup \{c\})\big) - L(c)$$
2. **Verified effective-resistance reduction (graph-flow geometry):**
   $$I_{\text{flow}}(c) = \frac{\Delta \sum_{(u,v)} \big(R_{\text{eff}}^{G}(u,v) - R_{\text{eff}}^{G \cup \{c\}}(u,v)\big)}{L(c)}$$
   computed stochastically via random node-pair sampling on the graph Laplacian and gated strictly on verified downstream use.
3. **Distance-weighted verified reuse (fast local RCD proxy):**
   $$I_{\text{bridge}}(c) = \frac{\sum_{u \in \text{premises}(c),\, v \in \text{unlocked}(c)} w\big(d_G(u,v)\big)}{1 + L(c)}$$
4. **Cross-domain held-out predictive gain (empirical world models):**
   $$I_{\text{pred}}(c) = \sum_{k \in \text{domains}} \Delta \text{bits}_{\text{held-out}}(k \mid c) - L(c)$$

---

### 2.3 Emergence and endogenous modification of goals

Consider two units whose local references are $3+z_1$ and $7+z_2$. Each corrects its output by half the summed error. Their next total is $10+2m$, where $m=(z_1+z_2)/2$. This permits compensation for a clamped output if its sensor still reports. To separate selection from execution, let each memory update by

$$z_i' = z_i/2 + g m/(1+|m|), \qquad 0\le g\le1.$$

The memory difference halves. Writing $u=|m|$ gives

$$u'-u = \frac{u(2g-1-u)}{2(1+u)}.$$

The update is increasing and preserves sign. Thus for $g\le1/2$ all trajectories return to the original total. Above threshold a nonzero initial imbalance selects one of two defended totals $10\pm2(2g-1)$. Exact symmetry persists. Replacing each neighbor signal with zero while retaining the original weights makes both memories decay. The coupled system can maintain a preference unavailable to the isolated units. The model supplies the possible branches and says nothing about their fitness. See [the proof and intervention tests](proofs/GoalDynamics.md#8-a-collective-that-selects-and-defends-a-new-reference).

### 2.4 Predictive abstraction across iterated dynamics spaces

A description $q$ permits an exact deterministic update under edit $U$ precisely when

$$q(x)=q(y)\implies q(Ux)=q(Uy).$$

Necessity follows by applying the same abstract update. For sufficiency assign each abstract state the image of any representative after the edit. The implication makes this choice immaterial. Iteration preserves every finite edit sequence.

If the condition fails, separate states according to their complete future response signatures. Within a present description $y$, let $d(y)$ count those signatures. An encoder that sees the underlying state before any edits must convey $\lceil\log_2\max_y d(y)\rceil$ bits in the worst case with fixed-length messages and a free shared decoder. Distinct signatures require distinct messages within each description, and indexing them suffices. This applies both to configurations under rewrites and to rules under modifications. A system can be predictable in ordinary operation yet require extra distinctions after damage. [Appendix 9–12](proofs/GoalDynamics.md) gives the proofs, counterexamples and a memory reconstruction task.

### 2.5 Coupled-observable reconstruction (Takens) and the control dual

Living tissues and brains are **coupled analog substrates** (`coupled_analog_substrate` in `TAME_WM/definitions/observable_control.jsonl`): while DNA specifies the molecular parts list and bioelectric patterns act as a macroscopic state layer, there is no clean hardware/software boundary because electrical states and physical structure continuously co-modify one another.

This dissolves vague appeals to "emergence" into two concrete dynamical-systems properties:
1. **Observability via Takens' embedding theorem (`delay_embedding_observable`):** In a dissipative coupled dynamical system whose trajectories collapse onto a low-dimensional attractor, a single generic system-level observable $h$ coupled to the rest of the degrees of freedom reconstructs the full attractor manifold diffeomorphically from its time-delay coordinates $(h(x_t), h(x_{t-\tau}), \dots, h(x_{t-(m-1)\tau}))$. Macro-level predictiveness is therefore geometric reconstruction rather than an unanalyzed emergent property.
2. **The control dual (`observable_control_dual`):** When that same observable is *bidirectionally* coupled to the underlying microstate—as resting membrane potential patterns $V_{\text{mem}}(x, t)$ are in somatic tissues—perturbing it injects a control vector directly onto the reconstructed attractor manifold. Transient bioelectric forcing can therefore steer a tissue across basin boundaries (e.g., rewriting target morphology or normalizing tumor behavior without altering DNA) without micromanaging individual molecular variables. Conversely, damage or aging modes that are decoupled or irreversible relative to $h$ lie outside its controllable subspace (`cone_reach`) and still require direct molecular or structural repair.

**Cross-domain prediction (brain and neural electricity):** The same observable–control dual is recorded in `TAME_WM/hypotheses.jsonl` (`sha256:38d1b5d6…`) as an explicit prediction for neural systems: macroscopic electrical activity across neural populations both embeds the coupled cellular/synaptic attractor over time (Takens reconstruction) and serves as a bidirectional control handle capable of steering brain-state trajectories across basins via targeted spatiotemporal electrical forcing, subject to the same reachability limits for decoupled or irreversible structural states.

## 3. Simulation Identifiability of Four Geometric Stress Readings

In Levin (2022), "stress" drives systems across problem space, but the prose admits four distinct dynamical interpretations:
- **S1 (Error gradient):** Directed drift $-\nabla_g V$ scaled by error magnitude.
- **S2a (Temperature / diffusion):** Isotropic stochastic noise whose amplitude grows with error.
- **S2b (Run-and-tumble):** Persistent headings redrawn stochastically when error stops falling.
- **S3 (Gated directed flow):** Fixed-speed directed movement gated on/off by error threshold.

Using `TAME_support/simulate_stress_readings.py` (seed `20261108`, $d=20$, 30 animals per cohort, 6 intervals, 400 cohorts per regime, observation noise $\sigma \in \{0.01, 0.03, 0.06\}$), we score two observables directly measurable on biological correction trajectories (such as craniofacial remodeling): step alignment toward target ($A$) and speed-versus-error scaling exponent ($\beta$).

| Stress Reading ($\sigma = 0.01$) | Alignment $A$ median [5th, 95th] | Speed–Error $\beta$ median [5th, 95th] | Median Final Error |
|---|---|---|---|
| **S1** Error gradient (isotropic) | `0.920` `[0.904, 0.934]` | `1.080` `[1.021, 1.152]` | `0.048` |
| **S1** Error gradient (metric spread 4) | `0.836` `[0.821, 0.853]` | `1.231` `[1.159, 1.306]` | `0.113` |
| **S2a** Temperature / diffusion | `0.004` `[-0.023, 0.034]` | `0.593` `[0.428, 0.747]` | `1.568` |
| **S2b** Run-and-tumble (isotropic) | `0.234` `[0.217, 0.253]` | `0.162` `[-0.111, 0.424]` | `0.828` |
| **S2b** Run-and-tumble (modular $10\times 2$D) | `0.559` `[0.534, 0.584]` | `0.222` `[0.066, 0.367]` | `0.471` |
| **S3** Gated directed flow | `0.952` `[0.941, 0.960]` | `0.140` `[-0.021, 0.291]` | `0.049` |

**Result:** Even with anisotropic metric spread (`4x`), the four mechanisms occupy non-overlapping regions of $(A, \beta)$ space: S1 has high $A$ and $\beta \approx 1$; S3 has high $A$ and $\beta \approx 0$; S2a has $A \approx 0$ and $\beta \approx 0.6$; S2b has intermediate $A$ and $\beta \approx 0.2$. TAME's verbal stress construct is therefore empirically resolvable on real morphogenetic time series.

---

## 4. Preregistered Empirical Tests on Levin-Lab Code and Data

Both tests below were preregistered in `tests/PREDICTIONS.md` (written 2026-11-25, hash-verified by `tests/prereg.py`) before running analysis, using upstream Levin-lab repositories (`Zhangtaining/cell_research@1fd2bd5` and `wesleypclawson/GRN_ODE@aaa60c3`).

### 4.1 Test 1 (Supported): Intrinsic Geodesics Eliminate Apparent Delayed Gratification in Self-Sorting Arrays

**Background:** Zhang, Goldstein & Levin (2023; arXiv:2401.05375) reported that decentralized sorting cells exhibit "delayed gratification" (temporarily moving away from sorted order to navigate around frozen cells), scored using adjacent out-of-order pairs (`descents`).

**Preregistered prediction:** Scoring the exact same trajectories under each cell type's **intrinsic move-graph geodesic**—Kendall distance (adjacent swaps) for bubble and insertion cells, Cayley distance (arbitrary swaps) for selection cells, and restricted geodesics for immovable frozen cells—will yield strictly lower delayed gratification than `descents`.

**Results (`tests/sorting_dg/`, $n=100$, 100 repetitions, 0–5 movable and immovable frozen cells, seed `20261119`):**
- **Bubble & Insertion:** Under `descents`, per-episode DG is `0.37–0.57` (bubble) and `0.50–1.16` (insertion; `1.08–1.16` with immovable frozen cells, closely reproducing the paper's `1.10–1.19`). Under Kendall and restricted Kendall geodesics, **delayed gratification is identically `0`** across every single run, with zero backward moves. Mathematically, this is forced: swapping any out-of-order adjacent pair always reduces Kendall inversion count by 1.
- **Selection:** Under `descents`, ~2% of moves go backward (per-episode DG `2.5–3.0`). Under the Cayley geodesic, ~45% of moves go backward **independent of frozen cells** (`45.2%` with 0 frozen cells vs. `45.0%` with 5 immovable frozen cells; per-episode DG `0.30–0.48`). The backward moves reflect route inefficiency rather than obstacle-driven patience. (We also note an implementation quirk in the upstream DG script, which returns a sum rather than a mean on its usual exit; per-episode scoring above removes that artifact.)

**Takeaway:** Measured "patience" in Zhang et al. (2023) arises from a mismatch between the observer's coordinate (`descents`) and the agent's intrinsic move-graph metric. Formalizing TAME problem spaces with their intrinsic geodesic metric $g$ is therefore load-bearing: genuine obstacle-navigation detours can only be diagnosed relative to $d_g$.

### 4.2 Test 2 (Honest Negative Result): Static Structural RCD Does Not Predict GRN Memory Beyond Network Size

**Background:** Biswas, Clawson & Levin (2022; *IJMS* 24:285) quantified memory circuits across 35 BioModels ODE gene regulatory networks.

**Preregistered prediction:** Global structural RCD (directed paths of length $2$–$6$, no self-loops) of each network's regulatory graph correlates positively with `total_memory` ($\rho > 0$) and remains positive after controlling for node count ($\rho_{|n} > 0$) and outperforming raw path count.

**Results (`tests/grn_rcd/`, 35 BioModels networks; rebuilt ODE graphs reproduce published degrees for 35/35 networks):**
- Raw Spearman correlation: $\rho(\text{RCD}, \text{total\_memory}) = 0.742$ (permutation $p = 0.0001$).
- Controlling for node count: $\rho_{|n} = 0.226$ ($p \approx 0.20$, not significant).
- Controlling for nodes and edges: $\rho_{|n,e} = -0.001$.
- Baselines: node count alone $\rho = 0.918$; raw path count $\rho = 0.769$ ($\Delta\rho = -0.027$, 95% bootstrap CI `[-0.101, 0.032]`); self-loop count showed the strongest size-controlled association ($\rho_{|n} = 0.482$).

**Takeaway:** This preregistered test **fails**. Static graph wiring density adds no detectable predictive value for GRN memory capacity beyond size. Crucially, this aligns with Pigozzi, Goldstein & Levin (2025, *Communications Biology*), where associative conditioning increases integrative causal emergence *on activity trajectories* without changing wiring—which we test directly in Section 4.4.

### 4.3 Test 3 (Supported, with Control Discovery): Chimeric Algotype Clustering Splits Into Trajectory-Max Baseline + Kinematic Drift Segregation

**Background:** Zhang, Goldstein & Levin (2023) reported that mixing two sorting algotypes in one array produces spontaneous mid-sort clustering of same-algotype cells, framed as an emergent spatial competency without an explicit clustering objective.

**Preregistered prediction (`tests/PREDICTIONS.md`, 2026-12-09, `sha256[:16]=ca189de10cb8a3ec`):** If chimeric clustering is driven by kinematic asymmetry between flow rules (local $\pm 1$ diffusive swaps vs. global target jumps), then: (1) peak excess clustering above chance (`0.50`) will be strictly larger in `Bubble+Selection` than in `Bubble+Insertion` (95% CI > 0), while an identical-algotype `Bubble+Bubble` control stays small; and (2) `Bubble+Selection` will show strong global spatial stratification `|r(algotype, position)| > 0.25` at peak clustering and decay back near `0` at completion.

**Results (`tests/chimeric_clustering/`, $n=100$, 100 reps × 4 pairs, seed `20261209`, 100% sorted in 400/400 runs):**

| Chimeric Pair | Peak Excess Clustering `[95% CI]` | Final Excess `[95% CI]` | Peak `|r(type, pos)|` `[95% CI]` | Shuffled Null `|r|` | Kendall DG |
|---|---|---|---|---|---|
| **Selection + Insertion** | `+0.2014` `[0.1922, 0.2107]` | `+0.0033` `[-0.0070, 0.0136]` | **`0.4925`** `[0.4710, 0.5133]` | `0.0717` | `0.000` |
| **Bubble + Selection** | `+0.1790` `[0.1714, 0.1868]` | `-0.0068` `[-0.0170, 0.0036]` | **`0.2781`** `[0.2538, 0.3025]` | `0.0842` | `0.000` |
| **Bubble + Insertion** | `+0.1690` `[0.1622, 0.1757]` | `-0.0086` `[-0.0174, 0.0005]` | `0.0820` `[0.0695, 0.0947]` | `0.0810` | `0.000` |
| **Bubble + Bubble (control)** | **`+0.1221`** `[0.1168, 0.1275]` | `-0.0064` `[-0.0165, 0.0033]` | `0.1015` `[0.0874, 0.1162]` | `0.0654` | `0.000` |

- **Primary predictions confirmed:** `Bubble+Selection − Bubble+Insertion = +0.0100` (`[+0.0002, +0.0196]`), `Selection+Insertion − Bubble+Insertion = +0.0324` (`[+0.0219, +0.0432]`); global-vs-local pairs exhibit massive macroscopic position stratification (`|r| = 0.493` and `0.278`) while local-vs-local (`Bubble+Insertion`, `|r| = 0.082`) matches the shuffled null (`0.081`); and excess clustering collapses completely back to chance at completion across all 4 pairs. Even in chimeric arrays, Kendall geodesic delayed gratification remains identically `0.000` in all 400 runs.
- **Unexpected control discovery:** Contrary to our secondary expectation (`< 0.08`), the **identical-algotype `Bubble+Bubble` control** already reaches `+0.1221` peak excess (`62.2%` clustering) purely from taking a maximum over ~2,500 random-walk swaps. Roughly two-thirds of raw peak clustering is therefore an extreme-value baseline; true chimeric excess above the matched-trajectory control is `+0.0569` (`Bubble+Selection`), `+0.0793` (`Selection+Insertion`), and `+0.0469` (`Bubble+Insertion`).

### 4.4 Test 4 (Partially Supported — Model-Clustered Validation & Two-Phase Discovery): Dynamical Integration in Associative GRNs

**Background:** Pigozzi, Goldstein & Levin (2025; *Communications Biology*) reported that associative conditioning in BioModels GRNs increases integrative causal emergence (`emergence = synergy + causation` per upstream `plotting.py`) on activity trajectories.

**Preregistered prediction (`tests/PREDICTIONS.md`, 2026-12-09):** Analyzing the authors' published tables (`final.txt`: 808 biological circuits across 19 BioModels; `final_random.txt`: 1,888 random circuits from 1 random seed), we test whether dynamical integration increases in `train - relax` and `test - relax` **after strict model-level clustering** (taking each of the 19 independent BioModels' median first to prevent circuit-count pseudoreplication), and whether biological GRNs exceed random GRNs. *(Coverage note: `integrated.train/test` are `NaN` in all 808 rows of published `final.txt`; `synergy`, `causation`, `redundancy`, and `emergence = synergy + causation` have 100% paired coverage.)*

**Results (`tests/pigozzi_grn/results/pigozzi_summary.json`):**

| Measure & Phase | Bio Circuit Median (`% > 0`, $n=808$) | Bio **19-Model Clustered** Median `[95% CI]` (`% > 0`, sign $p$) | Random Circuit Median (`% > 0`, $n=1888$) | Bio vs. Rand (rank-biserial) |
|---|---|---|---|---|
| `causation` (`test - relax`) | `+0.0583` (`96.9%`) | **`+0.0101`** `[+0.00012, +0.0544]` (**`19/19`**, $p=3.8\times 10^{-6}$) | `+0.3261` (`65.1%`) | `-0.034` |
| `emergence` (`test - relax`) | `+0.0207` (`87.7%`) | **`+0.00046`** `[+0.00005, +0.0615]` (**`18/19`**, $p=7.6\times 10^{-5}$) | `+0.0578` (`52.9%`) | **`+0.118`** |
| `synergy` (`test - relax`) | `+0.00022` (`56.1%`) | `-0.00000` `[-0.0156, +0.00032]` (`9/19`, $p=1.0$) | `-0.0997` (`26.1%`) | **`+0.291`** |
| `synergy` (`train - relax`) | `-0.1378` (`1.6%`) | **`-0.0184`** `[-0.1395, -0.00051]` (**`0/19`**, $p=3.8\times 10^{-6}$) | `-0.5535` (`6.2%`) | `+0.219` |
| `emergence` (`train - relax`) | `-0.0336` (`3.8%`) | **`-0.00112`** `[-0.0335, -0.00033]` (**`1/19`**, $p=7.6\times 10^{-5}$) | `-0.1245` (`12.1%`) | `+0.172` |
| `redundancy` (`train - relax`) | `+0.0506` (`99.9%`) | **`+0.00366`** `[+0.00045, +0.0953]` (**`19/19`**, $p=3.8\times 10^{-6}$) | `+0.3564` (`99.8%`) | `-0.332` |

- **Takeaways:** (1) Post-training recall (`test - relax`) cleanly validates dynamical integration **even under strict 19-BioModel clustering** (`19/19` for causation, `18/19` for emergence), confirming dynamical integration where Test 2's static structural RCD failed. (2) Crucially, learning is **two-phase**: during active conditioning (`train`), external driving collapses synergy (`0/19` positive) and spikes redundancy (`19/19` positive); emergence rebounds above baseline only at recall (`test`). (3) Biological GRNs beat random GRNs on **synergy preservation/recovery** (`rank-biserial +0.291`) and **reliability of positive emergence** (`87.7%` vs. `52.9%` positive), whereas raw random circuit medians exceed biological medians (noting `final_random.txt` pools 1,888 circuits from a single random seed).

---

## 5. Retrospective Analyses

Both analyses below were formulated after inspecting the published summary rates and are explicitly separate from the four preregistered tests in `tests/PREDICTIONS.md`.

### 5.1 Regenerative target modification in planaria (Durant et al., 2017)

Durant et al. (2017) distinguished cryptic planaria from established double-headed animals. We ask whether one stochastic rule on the binary outcome of ordinary regeneration can reproduce both edited cohorts.

Write $p,t$ for the ordinary double-head probabilities and $q,r$ for the edited probabilities in the respective histories. A common binary channel with conditional probabilities $a,b$ implies

$$q=pa+(1-p)b \ge \min(p,1-p)\max(a,b) \ge \min(p,1-p)r.$$

The conservative main-text reconstruction gives $p=35/155$, $r=67/102$ and $q=1/100$. The shared rule requires at least 14.83% against 1% observed. With 66/102 from the alternative plot reading, the floor is 14.61%. Under binomial sampling, the simultaneous 95% lower bound on the shortfall remains 2.02 percentage points in the latter case. Technical replicate pooling prevents a batch-level check. These estimates assume comparable cohorts and compatible binary scoring of the persistent reset endpoint.

A common nonlinear shift in underlying odds can still fit. Thus the result constrains the description used for the intervention. It cannot establish autonomous goal creation, distinguish two molecular mechanisms, or locate the step at which selection changes. The [full analysis](tests/regenerative_memory/REPORT.md) covers rounding, cohort dependence, a later-round check and an untested transfer prediction.

### 5.2 Paired redundancy-to-synergy conversion in GRNs (Pigozzi et al., 2025)

In [Appendix 13](proofs/GoalDynamics.md), we formalize why recursive integration requires an externally grounded sensory firewall (`Dynamics.lean:grounded_firewall_forces_change`): ungrounded coherence optimization collapses into circular shortcuts (`wireheading_beats_action`), whereas grounded integration converts redundant driving into non-redundant macro-level handles (verified in a three-regime toy check in `tests/grounded_integration/integration_check.py`). As a retrospective empirical check on the 13 BioModels with matched randomized rewirings in Pigozzi et al. (2025), we tested whether evolved biological GRNs convert training-phase redundancy into post-training synergy (`train → test`: $\Delta\text{synergy} > 0$ and $\Delta\text{redundancy} < 0$) and escape a net-redundancy state (`synergy.test > redundancy.test`):

- **Two-phase flip (`train → test`):** Biological GRNs flip in **806/808 circuits (99.8%)** versus **1,281/1,888 (67.8%)** in random GRNs ($\text{Spearman}(\Delta\text{synergy}, \Delta\text{redundancy}) = -0.9704$ across biological circuits). Across all **13 matched BioModel pairs**, biological GRNs beat their own randomized topology **13/13 times** (median paired advantage **+48.7 percentage points**, exact two-sided sign test $p = 0.000244$).
- **Escaping net redundancy at recall:** **19/19** biological BioModels finish `test` with positive median `(synergy.test - redundancy.test)`, compared to **6/13** randomized models (Fisher exact $p = 0.000510$).
- **Qualifications:** On raw paired magnitude of `(synergy.test - redundancy.test)`, biological GRNs exceed random in only **8/13** pairs ($p = 0.58$), because two large randomized models (`BM 50`, `BM 69`) maintain large positive raw balances despite losing substantial synergy relative to `relax`. Net synergy retention (`synergy.test - synergy.relax`) favors biological GRNs in **10/13** pairs (median diff `+0.100`, $p = 0.092$). Moreover, `final_random.txt` contains a single rewiring seed (`seed=0`), and the circular-inference parallel in Appendix 13 is a structural analogy rather than a claim about GRN psychology. Reproducible script and summary: `tests/pigozzi_grn/analyze_paired_flip.py` and `tests/pigozzi_grn/results/paired_flip_summary.json`.

## 6. Limitations and Preregistered Next Steps

1. **Sorting traces:** Our Test 1 & Test 3 drivers execute upstream cell classes atomically in random order (matching single-lock compare-and-swap interleaving) rather than OS thread scheduling, as raw `.npy` traces were not published.
2. **GRN ODE kinetic simulation:** Test 2 lacked kinetic parameters in `GRN_ODE`, and Test 4 analyzed Pigozzi et al.'s published summary tables (`final.txt` / `final_random.txt`, where `final_random.txt` comes from 1 random seed and `integrated.train/test` are `NaN`). Re-simulating BioModels SBML trajectories directly to compare state-dependent Jacobian RCD and $\Delta R_{\text{eff}}$ against $\Phi_{\text{ID}}$ is the next simulation step.
3. **Direct biological test of $(A, \beta)$ stress separation:** Applying Section 3's identifiability test to real time-lapse craniofacial remodeling trajectories (*Xenopus* Picasso tadpoles) is an immediate experimental collaboration target.
4. **Formal-search test of $\Phi_1 + \Phi_2$:** Racing $I_{\text{MDL}}$, verified $\Delta R_{\text{eff}}$, and static RCD under matched compute budgets on formal derivation graphs (`creative_ai` / WMFS / Lean).

---

## 7. Reproducibility

Run `lean proofs/Dynamics.lean` and `python3 -m pytest -q tests/test_dynamics.py`. WMFS checks record integrity. The [proof guide](proofs/GoalDynamics.md) identifies the claims separately verified in Lean. The historical prediction file and its hashes are unchanged.


All world-model records, preregistration hashes, simulation outputs, and test suites are open-source in [`DMSI/tame-wm`](https://git.dmsinstitute.org/DMSI/tame-wm) (GitHub mirror: [`dms-institute/tame-wm`](https://github.com/dms-institute/tame-wm); code: Apache-2.0; world-model records and writing: CC-BY-4.0):
- World model verification: `python3 /path/to/world-model/tools/wmfs.py check TAME_WM` → `ACCEPTED`
- Stress simulation: `python3 TAME_support/simulate_stress_readings.py`
- Test 1 (sorting geodesics): `python3 tests/sorting_dg/run_sorting.py` + `analyze_sorting.py`
- Test 2 (GRN static RCD): `python3 tests/grn_rcd/analyze_grn.py --outcome total_memory`
- Test 3 (chimeric clustering): `python3 tests/chimeric_clustering/run_chimeric.py --n 100 --reps 100`
- Test 4 (Pigozzi et al. dynamical integration): `python3 tests/pigozzi_grn/analyze_pigozzi.py` (retrospective paired flip: `python3 tests/pigozzi_grn/analyze_paired_flip.py`)

---

## References

- Durant, F., Morokuma, J., Fields, C., Williams, K., Adams, D. S., & Levin, M. (2017). [Long-Term, Stochastic Editing of Regenerative Anatomy via Targeting Endogenous Bioelectric Gradients](https://doi.org/10.1016/j.bpj.2017.04.011). *Biophysical Journal*, 112, 2231–2243.

- Biswas, S., Clawson, W., & Levin, M. (2022). Learning in transcriptional network models: Computational discovery of pathway-level memory and effective interventions. *International Journal of Molecular Sciences*, 24(1), 285.
- Levin, M. (2022). Technological approach to mind everywhere: An experimentally-grounded framework for understanding diverse bodies and minds. *Frontiers in Systems Neuroscience*, 16:768201.
- Pigozzi, F., Goldstein, A., & Levin, M. (2025). Associative learning in gene regulatory networks increases integrative causal emergence. *Communications Biology*.
- Zhang, T., Goldstein, A., & Levin, M. (2023). Classical sorting algorithms as a model of morphogenesis: Self-sorting arrays reveal unexpected competencies in a minimal model of basal intelligence. *arXiv:2401.05375*.
