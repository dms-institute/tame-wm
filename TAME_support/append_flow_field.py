#!/usr/bin/env python3
"""One-time append of the flow-field rivals to TAME_WM (written by Claude).

Adds records only. It stops before writing if a quote is not in its source or if
these records are already present.

Usage: append_flow_field.py WM_FOLDER SOURCE_DIR
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "TAME_support"))
from build_tame_wm import PAGE_FURNITURE, SOURCES, squash  # noqa: E402
from wmfs import canonical, record_id  # noqa: E402

import re  # noqa: E402

OWNER = "david"
AUTHOR = "claude-opus-5-5"
AT = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
TRANSCRIPT = "session-notes/2026-11-08-tame-wm.md"
SPEC = "https://claude.ai/artifact/D1MxiGwxzhsaRw1ZWEi7hD"
IMPORTS = ("rc", "rcd", "motif", "d_spaces")


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def main():
    wm, source = Path(sys.argv[1]), Path(sys.argv[2])
    definitions = [r for path in sorted((wm / "definitions").glob("*.jsonl")) for r in rows(path)]
    hypotheses = rows(wm / "hypotheses.jsonl")
    term = {r["term"]: r["id"] for r in definitions}
    claim = lambda prefix: next(r["id"] for r in hypotheses if r["text"].startswith(prefix))
    existing_observations = rows(wm / "observations.jsonl")
    passage = lambda part: next(r["id"] for r in existing_observations if part in r["text"])

    new_observations, new_definitions, new_hypotheses = [], [], []
    ids = {}

    def finish(key, record, bucket):
        record["id"] = record_id(record)
        ids[key] = record["id"]
        bucket.append(record)

    def observe(key, text, link, digest):
        finish(key, {"kind": "observation", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal",
                     "text": text, "link": link, "link_sha256": digest, "measured": None, "agreement": None}, new_observations)

    def define(key, name, text):
        finish(key, {"kind": "definition", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal", "text": text,
                     "term": name, "subkind": "word", "slots": [], "supersedes": None}, new_definitions)

    def hypothesis(key, text, premises):
        finish(key, {"kind": "hypothesis", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal", "text": text,
                     "from": premises, "checked": None, "prediction": None, "evidence": None}, new_hypotheses)

    # Quotes are checked against the same fetched text the seed used.
    levin = squash(re.sub(PAGE_FURNITURE, "\n", (source / SOURCES["levin"][2]).read_text(encoding="utf-8")))
    spec = squash((source / "spec/spec.txt").read_text(encoding="utf-8"))
    stress_quote = "Stress can arise via discord between external states and the Self's needs, between sensory stimuli and expectations, or between the goals of multiple subsystems within an agent"
    surprise_quote = "Under this reading, surprise is the local mismatch between H and O, and step distance is distance from O along the flow."
    metric_quote = "It needs a metric on statements, or H cannot reach unseen ones."
    weights_quote = "Nothing in the format would change, because the fields could be computed from the records as three weighted directed edge sets."
    # A page break interrupts this sentence in the PDF, so each side is checked.
    cut = stress_quote.index("external states")
    if squash(stress_quote[:cut]) not in levin or squash(stress_quote[cut:]) not in levin:
        raise SystemExit("Levin stress quote not found")
    for quote in (surprise_quote, metric_quote, weights_quote):
        if squash(quote) not in spec:
            raise SystemExit(f"spec quote not found: {quote[:50]}")

    dmst_file = ROOT / "DMST_WM/hypotheses.jsonl"
    dmst_digest = hashlib.sha256(dmst_file.read_bytes()).hexdigest()
    observe("O_choice", 'David, asked whether to record the single RCD gradient, the three coupled fields, or both as named rivals, answered "3", meaning both as rivals.', TRANSCRIPT, None)
    observe("O_field", 'DMST_WM/hypotheses.jsonl holds the statement "Knowledge is a flow field in semantic space, specifically the RCD gradient." (record eb9ffcc66d38).', "DMST_WM/hypotheses.jsonl", dmst_digest)
    observe("O_choice_rule", 'DMST_WM/hypotheses.jsonl holds the statement "Fundamental awareness picks the next distinction with probability e^(delta RCD)/Z, a partition function with no temperature, using the summed delta RCD of the points involved in a rewrite." (record 5944aa).', "DMST_WM/hypotheses.jsonl", dmst_digest)
    observe("O_three", 'The WMFS doc, revision 28, marks as tentative and not part of WMFS the idea of FL as a background space with D, H and O as three coupled flow fields, and says David has not decided it.', SPEC, None)
    observe("O_surprise", f'The WMFS doc, revision 28, reads: "{surprise_quote}"', SPEC, None)
    observe("O_metric", f'The WMFS doc, revision 28, reads: "{metric_quote}"', SPEC, None)
    observe("O_weights", f'The WMFS doc, revision 28, reads: "{weights_quote}"', SPEC, None)
    observe("O_stress_expect", f'Levin 2022, Glossary, Stress, reads: "{stress_quote}"', SOURCES["levin"][0],
            hashlib.sha256((source / SOURCES["levin"][1]).read_bytes()).hexdigest())

    define("F_flow", "edge_flow", "An antisymmetric number on each pair of linked statements, net movement from one to the other. Defining it needs a weight on each edge.")
    define("F_hodge", "non_gradient_fraction", "The share of an edge flow's squared size left after removing its best fit as differences of one scalar on the nodes, by Hodge decomposition on the graph. It is 0 exactly when the flow is a gradient.")

    d = lambda name: term[name]
    new_ids = dict(term)
    dmst_lines = [
        line for line in (ROOT / "DMST_WM/definitions/dmst.jsonl").read_text(encoding="utf-8").splitlines()
        if json.loads(line)["term"] in IMPORTS
    ]
    if len(dmst_lines) != len(IMPORTS):
        raise SystemExit("expected four DMST definitions")
    for line in dmst_lines:
        new_ids[json.loads(line)["term"]] = json.loads(line)["id"]
    d = lambda name: new_ids[name]

    hypothesis("H_single", "[DMST] RIVAL 'field_single_rcd_gradient': knowledge is one flow field on semantic space, the gradient of RCD. Rival to 'field_three_coupled'.", [ids["O_field"], ids["O_choice"], d("rcd"), d("motif")])
    hypothesis("H_three", "[DAVID] RIVAL 'field_three_coupled', tentative and undecided: D, H and O are three coupled flow fields on FL. D is an exact rewrite, H is probabilistic expectation, O is sparse and time-stamped. If adopted, this changes 'FL is the definitions layer'. Rival to 'field_single_rcd_gradient'.", [ids["O_three"], ids["O_choice"], ids["O_surprise"]])
    hypothesis("H_separate", "[CLAUDE] Candidate separating test for the two field rivals: non_gradient_fraction of the expectation flow. A strict RCD gradient gives 0, while three coupled fields leave room for more. Cycles are not the only sign: an acyclic transitive triangle with equal weights also has a non-gradient part. No numeric range is recorded, because the test cannot run yet: the exact RCD metric is not agreed and edges have no weights.", [ids["H_single"], ids["H_three"], ids["F_hodge"], ids["F_flow"], d("rcd")])
    hypothesis("H_no_weights", "[CLAUDE] The WMFS doc says the fields could be computed from records as weighted directed edge sets, but no WMFS record has a weight field. Record-level 'from' links also form a directed acyclic graph, since a content-hash id cannot point at a later record, so cycles could appear only between claims. Testing either field rival needs a stated source of edge weights.", [ids["O_weights"], ids["F_flow"]])
    hypothesis("H_metric_gap", "[CLAUDE] RCD is a scalar, so in option_space_smooth or option_space_graph it is a candidate potential and not a metric. A metric on statements is a separate missing object, which the WMFS doc says H needs to reach unseen statements. Under the invariance theorems, fixed edges and a fixed RCD give rest points that do not depend on that metric, so the question of which concepts are attractors could be studied before the metric is settled.", [ids["O_metric"], d("rcd"), claim("[CLAUDE] Theorem, unchecked by any verifier. In option_space_smooth"), claim("[CLAUDE] Theorem, unchecked by any verifier. In option_space_graph")])
    hypothesis("H_self_modify", "[CLAUDE] RC is computed from the relation graph, so adding a relation changes RCD itself. Learning would then change the potential as well as position on it. option_space_smooth and option_space_graph hold V fixed unless something changes it, so neither frame yet captures this.", [ids["H_single"], d("rc"), d("rcd"), d("option_space_smooth"), d("option_space_graph")])
    hypothesis("H_graph_base", "[CLAUDE] DMST's base favors the rival backbone 'graph_geometry' over David's smooth backbone: RC counts paths and d0 distance counts relations. Any smooth version would need a stated limit from these discrete quantities.", [claim("[CLAUDE] RIVAL backbone 'graph_geometry'"), claim("[DAVID] Differential geometry"), d("rc"), d("d_spaces")])
    hypothesis("H_temperature", "[CLAUDE] The DMST selection rule e^(delta RCD)/Z fixes its scale and has no temperature parameter, so the reading stress_reading_temperature, where stress changes a temperature, has no slot in it at the fundamental level. The rule is stated for fundamental awareness and TAME's stress for cell collectives, so a higher-level effective temperature is not excluded.", [ids["O_choice_rule"], d("stress_reading_temperature"), passage('turning up the global system "energy"')])
    hypothesis("T_field", "[TRANSLATION partial] DMST's flow field on semantic space and Levin's option space. Both place knowledge or competence as structure on a space an agent moves through, and Levin calls that space virtual, belonging to an agent's self-model. Levin's spaces include morphospace and transcriptional space and DMST's is semantic. Levin states no field on his spaces.", [ids["O_field"], d("option_space_tame"), passage("in an important sense virtual")])
    hypothesis("T_surprise", "[TRANSLATION partial] Tentative WMFS surprise, a local mismatch between H and O, and Levin's stress. Levin lists discord between sensory stimuli and expectations as one source of stress, which matches. He also lists discord with needs and between subsystems, which surprise does not cover.", [ids["O_surprise"], ids["O_stress_expect"], d("stress_tame")])
    hypothesis("H_intel_soften", "[CLAUDE] Candidate softening of the conflict between DMST and Levin on intelligence, not a replacement for that translation record: integrating information updates the field, and navigating follows it. They would then be two aspects of one field. This is untested and depends on the field existing in a usable form.", [claim("[TRANSLATION conflicting] DMST: intelligence"), ids["T_field"]])

    present = {r["id"] for r in definitions + hypotheses + existing_observations}
    if present & set(ids.values()) or present & {json.loads(line)["id"] for line in dmst_lines}:
        raise SystemExit("these records are already present")

    dump = lambda items: "".join(canonical(item).decode("utf-8") + "\n" for item in items)
    with (wm / "observations.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(dump(new_observations))
    with (wm / "hypotheses.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(dump(new_hypotheses))
    with (wm / "definitions/dmst_imported.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(line + "\n" for line in dmst_lines))
    (wm / "definitions/flow_field.jsonl").write_text(dump(new_definitions), encoding="utf-8")
    print(f"appended {len(new_observations)} observations, {len(new_hypotheses)} hypotheses, {len(new_definitions)} new and {len(dmst_lines)} imported definitions")


if __name__ == "__main__":
    main()
