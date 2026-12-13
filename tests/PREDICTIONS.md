# Predictions

Fill in a section before running its analysis. The analysis scripts refuse to run while a
section still has a TODO or no `Written on:` date. Each results file records a hash of this
file, so a prediction edited after the run will no longer match.

<!-- sorting:begin -->
## Test 1: Delayed gratification in self-sorting arrays

Source: Zhang, Goldstein & Levin 2023 (arXiv:2401.05375), using the authors' own cell code.
Delayed gratification is scored on the same traces under several distances to the goal
(see `sorting_dg/metrics.py`):

| distance | what it is |
|---|---|
| descents | adjacent pairs out of order. The paper's delayed-gratification score uses this. |
| hamming, footrule | cells not in place; summed displacement |
| kendall | shortest path to sorted when moves are adjacent swaps (bubble and insertion cells) |
| cayley | shortest path to sorted when moves are any swaps (selection cells) |
| kendall_restricted, cayley_restricted | the same, with immovable frozen cells, to the closest reachable state |

Conditions: bubble, insertion and selection; 0–5 frozen cells; movable and immovable frozen cells.
n = 100, 100 repetitions each.

Choices to confirm (defaults in brackets):
- Frozen cells may be duplicates, as in the published code [yes]. Confirmed: yes (published setting)
- For immovable frozen cells, the goal is the closest reachable state as defined in `metrics.py` [yes]. Confirmed: yes

Written on: 2026-11-25

Prediction:
Under the geodesic for each cell type's own moves (kendall for bubble and insertion, cayley
for selection; the restricted versions with immovable frozen cells), delayed gratification is
lower than under the paper's measure (descents). Whatever remains under the geodesic is
genuine patience.

What result would count against it:
The backward steps are just as large under the geodesic as under the paper's measure.

Note: drafted by Claude from David's WM records and approved by David ("Go"). Before writing
it, David had been told that bubble and insertion cells only swap out-of-order pairs and that
selection cells can swap an in-order pair next to a frozen cell.
<!-- sorting:end -->

<!-- grn:begin -->
## Test 2: RCD and memory in gene regulatory networks

Source: Biswas, Clawson & Levin 2022 (IJMS 24:285), 35 BioModels ODE networks. The memory
results are the authors' own (`third_party/GRN_ODE/ODE_New.mat`). The graphs are rebuilt
from their stored equations, and the rebuild reproduces their saved degrees for all 35.

Predictors: RCD (current definition), C_D (alternative definition), and the baselines
n_nodes, n_edges, n_self_loops, density, mean_degree, n_cycles_le_lmax, largest_scc,
raw_paths_2_to_lmax.

Outcomes, defined in `grn_rcd/outcomes.py`: total_memory, n_types, memory_fraction, has_associative.

Choices to fix before running (defaults in brackets):
- Primary outcome: total_memory
- Directed paths [yes]: yes
- "Directly linked" means an edge in either direction, or only s -> t ["either"]: either
- Path cutoff lmax [6]: 6
- Self-loops count as relations [no]: no
- Scope: one value per network, or mean of radius-2 neighbourhoods ["global"]: global
- Edge matching: whole reaction names [default], or the authors' MATLAB substring matching (`--matlab-contains` in `extract_graphs.py`): whole names

Written on: 2026-11-25

Prediction:
RCD correlates positively with total_memory (Spearman rho > 0), and the correlation holds
after controlling for network size (rho|n > 0).

What result would count against it:
The size-controlled correlation rho|n is about 0, or RCD does no better than raw path count
(raw_paths_2_to_lmax).

Note: drafted by Claude from David's WM records and approved by David ("Go").
<!-- grn:end -->

<!-- chimeric:begin -->
## Test 3: Chimeric algotype clustering as kinematic drift segregation

Source: Zhang, Goldstein & Levin 2023 (arXiv:2401.05375), using the authors' own cell classes
(`third_party/cell_research/modules/multithread/*SortCell.py`), run with the same single-lock
random-order atomic driver pattern as Test 1.

Conditions: 50/50 chimeric arrays of length n = 100 (50 cells per algotype, unique values 0..99
randomly shuffled, random algotype assignment), 100 repetitions per pair, seed 20261209:
- Bubble + Selection (large move-range asymmetry: local +-1 swaps vs global target jumps)
- Bubble + Insertion (both local-neighborhood moves)
- Selection + Insertion (global target jumps vs local prefix insertion)
- Bubble + Bubble control (identical flow rule, two labels)

Metrics tracked at every move along each trajectory:
- `clustering`: fraction of adjacent pairs (i, i+1) sharing the same algotype (chance = 0.50;
  excess clustering = clustering - 0.50).
- `peak_excess`: maximum excess clustering along the trajectory.
- `final_excess`: excess clustering once the array is sorted (or at step cap).
- `pos_corr_at_peak`: |Pearson r| between algotype indicator (0/1) and array index i at the
  step of peak clustering (measures global spatial stratification vs uniform local kin patches).
- `kendall_dg_episodes`: per-episode delayed gratification under the Kendall geodesic.

Written on: 2026-12-09

Prediction:
1. (Flow-asymmetry ordering) Peak excess clustering is strictly larger in Bubble + Selection
   than in Bubble + Insertion (95% bootstrap CI of difference > 0), and Bubble + Bubble control
   remains near chance (mean peak excess < 0.08).
2. (Spatial stratification & transience) At peak clustering in Bubble + Selection, algotypes
   are spatially stratified along the array (mean |r(algotype, position)| > 0.25, significantly
   above shuffled-label baseline), and excess clustering decays back near 0 at completion
   (|mean final_excess| < 0.03).

What result would count against it:
Bubble + Insertion clusters as strongly as or more than Bubble + Selection; or Bubble + Selection
peak clustering is spatially unstratified (mean |r| <= 0.10) or persists after sorting completes.
<!-- chimeric:end -->

<!-- pigozzi:begin -->
## Test 4: Dynamical integration shift during associative learning in real vs. random GRNs

Source: Pigozzi, Goldstein & Levin 2025 (Communications Biology), official published tables
`third_party/IntegratedInformationGeneRegulation/final.txt` (808 circuits across 19 BioModels)
and `final_random.txt` (1,888 circuits across random GRNs).

Analysis protocol (fixed before inspecting values beyond the 10-line header check):
- Inspect exact non-NaN coverage for all five published measure families (`synergy`, `causation`,
  `redundancy`, `integrated`, `emergence`) across `relax`, `train`, and `test`.
- For every measure with valid paired (`train - relax` and `test - relax`) data:
  1. Compute circuit-level median & mean shift (`train - relax`, `test - relax`) and fraction > 0.
  2. Compute **model-clustered** statistics across the 19 independent BioModels (taking each
     BioModel's median shift first, then Wilcoxon signed-rank + 10,000-draw cluster bootstrap 95% CI)
     to prevent pseudoreplication from uneven circuit counts per BioModel.
  3. Compare biological GRN shifts (`final.txt`) against random GRN shifts (`final_random.txt`)
     using Mann-Whitney U and bootstrap difference of medians (both circuit-level and model-level).

Written on: 2026-12-09

Prediction:
1. Following Test 2's null for static structural RCD, dynamical integration (`synergy` and/or
   `causation` and/or `integrated`, whichever have valid paired coverage) increases during
   associative conditioning (`train - relax > 0`) and remains elevated at recall (`test - relax > 0`)
   in biological GRNs even after clustering by the 19 independent BioModels (cluster bootstrap 95% CI > 0).
2. Biological GRNs exhibit a larger positive dynamical integration shift than random GRNs
   (`final.txt` > `final_random.txt`).

What result would count against it:
No dynamical integration measure shows a positive `train - relax` or `test - relax` shift across
the 19 BioModels (95% cluster CI includes 0 or is negative), or random GRNs match/exceed
biological GRNs.
<!-- pigozzi:end -->
