# TAME_WM support files

Written by Claude. `../TAME_WM/` is WM TAME, a world model in WMFS, kept separate so it can be imported into WM DMST later.

```
python3 ../tools/wmfs.py check ../TAME_WM
python3 tame_view.py ../TAME_WM      # TAME in Levin's terms only
```

`build_tame_wm.py` wrote the seed once and refuses a non-empty folder. `append_flow_field.py` added the flow-field rivals once. To change anything, append new records, and use `supersedes` for definitions.

## Who said what

| Mark | Where | Meaning |
| --- | --- | --- |
| `[LEVIN 2022]` | hypotheses, each resting on quoted passages | Levin's claim, as testimony |
| `levin_tame.jsonl` | definitions | Levin's terms; wording is Claude's, with the passages cited |
| `[DAVID]` | hypotheses | David's position or the candidate mappings he pasted |
| `[DMST]` | hypotheses | Rival positions taken from WM DMST |
| `[CLAUDE]` | hypotheses | Claude's proposals, including the findings and rivals |
| `[TRANSLATION ...]` | hypotheses | Matching, partial or conflicting term pairs |
| `formalization.jsonl` | definitions | Claude's formal frames |
| `flow_field.jsonl` | definitions | Claude's terms for testing the flow-field rivals |
| `dmst_imported.jsonl` | definitions | Seven WM DMST definitions, copied unchanged |

Claude wrote every record, so all definitions remain proposals until David agrees to them.

## Limits to check before contacting Levin

- **Not read:** Chis-Ciure and Levin 2025, "Cognition all the way down 2.0" (Synthese, doi 10.1007/s11229-025-05319-6). Search results say it defines search efficiency and a weight function on problem spaces, but Springer blocked every fetch. It may overlap with the geometry layer and must be read first.
- **Novelty is unverified.** The searches found no differential-geometry formalization of TAME. That is weak evidence. The potential-plus-metric form for gene networks is already in Rand et al. 2021.
- **No real data has been analyzed.** Every prediction range comes from simulation. Evidence links are all empty because nothing has been measured.
- **Digitizing noise is unknown.** The speed test needs error at or below 0.03 of the initial error norm. A rough estimate puts real data near that limit, so a repeatability pilot comes first.
- **Unconfirmed citation.** Levin cites Pinet et al. 2019 for overshooting. The word does not appear in the main text of that paper; it may be in Fig. S4, which was not checked.
- **Hard-to-separate cases.** A real mechanism could mix readings or fall in the gaps between ranges (A between 0.60 and 0.65, beta between 0.8 and 1.0). That would count as none of the four.
- The two theorems are short arguments with no verifier run on them, so `checked` is null.
