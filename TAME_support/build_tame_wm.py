#!/usr/bin/env python3
"""One-time builder for TAME_WM, the seed of WM TAME (written by Claude).

Every quoted passage is checked against the text extracted from the hashed
source before any record is written. The script refuses to touch a folder that
already has records, because WMFS files are append-only: later changes are new
records, not a rerun.

Usage: build_tame_wm.py OUTPUT_FOLDER SOURCE_DIR
SOURCE_DIR holds the fetched sources listed in SOURCES.
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from wmfs import canonical, record_id  # noqa: E402

AT = "2026-11-09T02:21:34Z"
OWNER = "david"
AUTHOR = "claude-opus-5-5"

SOURCES = {
    "levin": ("https://www.frontiersin.org/articles/10.3389/fnsys.2022.768201/pdf", "paper/frontiers.pdf", "paper/frontiers_pdf.txt", "paper/frontiers_html.txt"),
    "rand": ("https://arxiv.org/pdf/2105.13722", "lit/rand.pdf", "lit/rand.txt", None),
    "pinet": ("https://dl.tufts.edu/downloads/7s75ds088?filename=s7526r62n.pdf", "lit/pinet_tufts.pdf", "lit/pinet.txt", None),
    "vandenberg": ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=3428595&rettype=xml", "lit/pmc3428595.xml", "lit/pmc3428595.txt", None),
    "shreesha": ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=11356093&rettype=xml", "lit/pmc11356093.xml", "lit/pmc11356093.txt", None),
}

CITATION = {
    "levin": "Levin 2022",
    "rand": "Rand, Raju, Saez, Corson and Siggia 2021",
    "pinet": "Pinet, Deolankar, Leung and McLaughlin 2019",
    "vandenberg": "Vandenberg, Adams and Levin 2012",
    "shreesha": "Shreesha and Levin 2024",
}


# Footer and running header that the PDF text extraction puts in the middle of sentences.
PAGE_FURNITURE = (
    r"Frontiers in Systems Neuroscience \| www\.frontiersin\.org\s+\d+\s+"
    r"(?:\w+ 2022 \| Volume 16 \| Article 768201\s+)?"
    r"(?:Levin\s+)?(?:TAME: Technological Approach to Mind Everywhere|Technological Approach to Mind Everywhere)?"
)


def squash(text):
    text = unicodedata.normalize("NFKC", text)
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        text = text.replace(a, b)
    return re.sub(r"[\s\-‐-―]+", "", text).lower()


class Builder:
    def __init__(self, source_dir):
        self.dir = Path(source_dir)
        self.digest = {}
        self.text = {}
        for key, (_, raw, extracted, extra) in SOURCES.items():
            self.digest[key] = hashlib.sha256((self.dir / raw).read_bytes()).hexdigest()
            body = (self.dir / extracted).read_text(encoding="utf-8")
            if key == "levin":
                body = re.sub(PAGE_FURNITURE, "\n", body)
            self.text[key] = [squash(body)]
            if extra:
                self.text[key].append(squash((self.dir / extra).read_text(encoding="utf-8")))
        self.ids = {}
        self.observations = []
        self.hypotheses = []
        self.definitions = {}
        self.quote_report = []

    def add(self, key, record):
        record["id"] = record_id(record)
        if key in self.ids:
            raise SystemExit(f"duplicate key {key}")
        self.ids[key] = record["id"]
        return record

    def r(self, key):
        return self.ids[key]

    def quote(self, key, source, where, passage, break_after=None):
        # break_after names the text just before a figure that interrupts the sentence in the PDF.
        cut = passage.index(break_after) + len(break_after) if break_after else len(passage)
        pieces = [squash(piece) for piece in (passage[:cut], passage[cut:]) if piece]
        found = [all(piece in text for piece in pieces) for text in self.text[source]]
        self.quote_report.append((key, source, found))
        if not found[0]:
            raise SystemExit(f"quote {key} is not in the hashed source {source}: {passage[:70]}")
        record = {
            "kind": "observation", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal",
            "text": f'{CITATION[source]}, {where}, reads: "{passage}"',
            "link": SOURCES[source][0], "link_sha256": self.digest[source],
            "measured": None, "agreement": None,
        }
        self.observations.append(self.add(key, record))

    def observe(self, key, text, link, digest):
        record = {
            "kind": "observation", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal",
            "text": text, "link": link, "link_sha256": digest, "measured": None, "agreement": None,
        }
        self.observations.append(self.add(key, record))

    def define(self, key, group, term, text, subkind="word", slots=()):
        record = {
            "kind": "definition", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal",
            "text": text, "term": term, "subkind": subkind,
            "slots": [{"name": n, "type": t} for n, t in slots], "supersedes": None,
        }
        self.definitions.setdefault(group, []).append(self.add(key, record))

    def claim(self, key, text, premises, prediction=None):
        record = {
            "kind": "hypothesis", "owner": OWNER, "author": AUTHOR, "at": AT, "form": "informal",
            "text": text, "from": [self.ids[p] for p in premises],
            "checked": None, "prediction": prediction, "evidence": None,
        }
        self.hypotheses.append(self.add(key, record))


def build(b, dmst_lines):
    q = b.quote

    # Levin 2022: the passages the core rests on.
    q("L_self_tenet", "levin", "Table 1", "The core of being a Self is the ability to pursue goals.")
    q("L_self_hallmarks", "levin", "section 'Specific Conceptual Components'", "The TAME framework takes the following as the basic hallmarks of being a Self: the ability to pursue goals, to own compound (e.g., associative) memories, and to serve as the locus for credit assignment (be rewarded or punished), where all of these are at a scale larger than possible for any of its components alone.")
    q("L_self_construct", "levin", "Glossary, Self", "A Self is a theoretical construct posited by external systems (such as scientists, engineers, and conspecifics) and by systems themselves (via internal self-models), which facilitates prediction and adaptive behavior by serving as an efficient, high-level target for intervention and control strategies.")
    q("L_agency", "levin", "Glossary, Agency", "a set of properties closely related to decision-making and adaptive action which determine the degree to which optimal ways to relate to the system (in terms of communication, prediction, and control) require progressively higher-level models specified in terms of scale of goals, stresses, capabilities, and preferences of that System as an embodied Self acting in various problem spaces.")
    q("L_goals_stressors", "levin", "Introduction", "I take goals (in the cybernetic sense) and stressors (as a system-level result of distance from one's goals) as key invariants")
    q("L_plasticity", "levin", "section 'Specific Conceptual Components'", "emphasizing plasticity (ability to reach a goal state from different starting points) and persistence (capacity to reach a goal (Schlosser, 1998) state despite perturbations).", break_after="ability to reach a goal")
    q("L_cone", "levin", "Figure 4 caption", "This defines a kind of cognitive light cone (a boundary to any agent's area of concern)")
    q("L_cone_scope", "levin", "Figure 4 caption", "it is not meant to represent the spatial extent of sensing or effector range, but rather the scale of events about which they care and the boundary of states that they can possibly represent or work to change.")
    q("L_capacity", "levin", "Table 3", "Each Self has a cognitive capacity defined by the spatial, temporal, and complexity metrics on the goals it can possibly pursue.")
    q("L_relativity", "levin", "section 'Specific Conceptual Components'", "Akin to Special Relativity, this formalization makes explicit that class of capacities (in terms of representation of classes of goals) that are forever inaccessible to a given agent")
    q("L_stress_setpoint", "levin", "Box 1", "Stress is a systemic response to a difference between current state and a desired setpoint")
    q("L_stress_scope", "levin", "Box 1", "The scope of states that an agent can possibly be stressed by, in effect, defines their degree of cognitive capacity.")
    q("L_stress_variable", "levin", "Glossary, Stress", "a system-level state which serves as a driver for homeostatic loops (operating over a variable that is progressively reduced as activity gets the system closer to its desired region of action space).")
    q("L_stress_free_energy", "levin", "Figure 10 caption", "perhaps with overall stress levels instantiating the free energy that the system is trying to minimize")
    q("L_stress_energy", "levin", "Box 1", 'By propagating unhappiness in this way (in effect, turning up the global system "energy" which facilitates tendency for moving in various spaces), this process recruits distant sub-agents to act, to reduce their own perception of stress.')
    q("L_stress_tumble", "levin", "Box 1", "It may be a process akin to run-and-tumble for bacteria, with stress as the indicator of when to move and when to stop moving, in physiological, transcriptional, or morphogenetic space.")
    q("L_gj_metadata", "levin", "section 'A Bioelectric Model of the Scaling of the Self'", "there are no metadata on that signal marking its origin; the recipient cell only knows that a calcium transient occurred, and cannot tell that this information does not belong to it.")
    q("L_gj_mnemic", "levin", "section 'A Bioelectric Model of the Scaling of the Self'", "this property of GJ coupling promotes the creation of a larger Self by partially erasing the mnemic boundaries between the parts")
    q("L_dissociate", "levin", "Table 3", "Selves can dissociate (scale down), as occurs in cancer, by shrinking the computational boundaries of some subunits that de-couple from the network.")
    q("L_intelligence", "levin", "Table 1", "Intelligence is the degree of competency of navigating any space (not just the familiar 3D space of motility), including morphospace, transcriptional space, physiological space, etc., toward desirable regions, while avoiding being trapped in local minima.")
    q("L_observer", "levin", "Table 1", "Estimates of intelligence of any system are observer-dependent, and say as much about the observer and their limitations as they do about the system itself.")
    q("L_detour", "levin", "Figure 5 caption", "temporarily getting further from its goal (a measurable degree of patience or foresight of any system in navigating its space, which can be visualized as a sort of energy barrier in the space, inset)")
    q("L_deform", "levin", "Table 1", "Each higher-level self deforms the option space for the lower level Selves, enabling them to follow energy minimization to achieve outcomes that look inevitable and simple at one scale, while serving intelligent goals at a higher scale.")
    q("L_geodesics", "levin", "section 'Specific Conceptual Components'", "An agent is an integrated holobiont to the extent that it distorts the option space, and the geodesics through it, for its subunits (perhaps akin to how matter and space affect each other in general relativity) to get closer to a high-level goal in its space.")
    q("L_gradients", "levin", "section 'Specific Conceptual Components'", "In turn, the higher-level system deforms the option space for the lower-level systems so that they do not need to be as clever, and can simply follow local energy gradients.")
    q("L_internal_models", "levin", "section 'Specific Conceptual Components'", "Agents (and their sub- and super-agents) construct internal models of their spaces", break_after="internal models of")
    q("L_virtual", "levin", "section 'Specific Conceptual Components'", "Thus, the space one is navigating is in an important sense virtual (belonging to some Agent's self-model)")
    q("L_persuadability", "levin", "Table 1", "Selves exist across a continuum of persuadability, and it is an empirical question as to where on this axis any given system lies (revealed by the ratio of prediction and control vs. effort and knowledge that needs to be input, for any given way of relating to that system).")
    q("L_persuasion_intrinsic", "levin", "Figure 2 caption", "to what level of control (ranging from brute force micromanagement to persuasion by rational argument) is any given system amenable, given the sophistication of its cognitive apparatus?")
    q("L_setpoint", "levin", "section 'Goal-Directed Activity in Morphogenesis'", "could it be possible to re-write the setpoint without rewiring the machine (i.e., in the context of a wild-type genome)?")
    q("L_two_head", "levin", "section 'Pattern Memory'", "Remarkably, the worms with abnormal head number are permanently altered to this pattern, despite their wild-type genetics")
    q("L_picasso", "levin", "section 'Goal-Directed Activity in Morphogenesis'", "the craniofacial organs move in novel, abnormal paths [sometimes overshooting and needing to return a bit (Pinet et al., 2019)] and stop when they get to the correct frog face positions.")
    q("L_genes", "levin", "section 'Not Just Philosophy'", "Significant and specific overlap are predicted for genes involved in morphogenesis and cognition (categories of memory and learning).")
    q("L_trainability", "levin", "section 'Not Just Philosophy'", "Another key prediction that remains to be tested (ongoing in our lab) is trainability of morphogenesis.")
    q("L_active_inference", "levin", "section 'Next Steps'", "On-going development is proceeding along lines including merging with other frameworks such as Active Inference")
    q("L_physics_goal", "levin", "section 'Specific Conceptual Components'", "Indeed, a kind of minimal goal-directedness permeates all of physics")
    q("L_rocks", "levin", "section 'Consciousness'", "rocks are not more conscious, and probably less, than particles in specific contexts")

    # Other sources.
    q("R_potential", "rand", "Introduction", "Then the differential equation model can be written effectively as a metric times the gradient of this potential all defined on a Riemann manifold.")
    q("R_restpoints", "rand", "section on Morse-Smale systems", "are the critical points of f (gij is positive definite), and the metric rotates and stretches the potential gradient so it coincides with the vector field.")
    q("R_nearly", "rand", "section on Morse-Smale systems", "at such points the gradient system has a special structure (e.g. the eigenvalues are real), while the MS system allows complex eigenvalues with nonzero real parts.")
    q("S_proportional", "shreesha", "Introduction", "in which stress is proportional to distance from their homeostatic setpoint")
    q("S_binary", "shreesha", "section 2.1", "Stress was a binary signal which indicated whether a particular cell was in its correct x,y coordinate position (with respect to the target) or not.")
    q("S_restless", "shreesha", "section 2.1", "Stressed cells were inherently driven to move somewhere (they possessed a sense of restlessness), the question of where to move to was based on another signal which we called the distress signal.")
    q("S_tunnel", "shreesha", "section 2.2", "the effect it had was a coercion of the fixed cell to create a passage (a de facto tunnel) for movement through it rather than by swapping with it")
    q("V_stop", "vandenberg", "Discussion", 'no "stop" signal is sent, and the organ continues to migrate.')
    q("V_landmarks", "vandenberg", "Methods", "For dorsal images, a total of 12 landmarks were determined")
    q("P_tracked", "pinet", "Results", "when we tracked the eye shape of individual tadpoles from the thioridazine experimental group, most of the experimental individuals that have abnormal eye shapes early on, match controls by stage 50 (Fig. S4).")

    b.observe("D_backbone", 'David, in the message that opened this session on 2026-11-08, wrote: "I think differential geometry is the best backbone."', "session-notes/2026-11-08-tame-wm.md", None)
    b.observe("D_attribution", "David, in the same message, set these rules: keep Levin's claims attributed to Levin, keep translation records where terms differ, and make differing predictions named rival hypotheses.", "session-notes/2026-11-08-tame-wm.md", None)
    b.observe("D_mappings", "David, in the same message, pasted a prior chat's candidate mappings for challenge: state spaces as manifolds; goals as target sets or attractors; stress as setpoint error or a gradient; deforming the option space as changing a metric or potential; scale-up as coarse-graining maps or fiber bundles; light cone as a reachable set; persuadability as control access.", "session-notes/2026-11-08-tame-wm.md", None)
    dmst_digest = hashlib.sha256((ROOT / "DMST_WM/hypotheses.jsonl").read_bytes()).hexdigest()
    b.observe("D_no_bayes", 'DMST_WM/hypotheses.jsonl holds the statement "Everything should be state-space and field based, with no Bayesian layer, starting from a metric on a system\'s state space." (record 1d1bed808d97).', "DMST_WM/hypotheses.jsonl", dmst_digest)
    sim = ROOT / "TAME_support/simulate_stress_readings.out.json"
    b.observe("C_simulation", "TAME_support/simulate_stress_readings.py (seed 20261108, 30 animals, 6 intervals, 400 simulated cohorts per case) produced this output on simulated data only. With digitizing error at or below 0.03 of the initial error norm: alignment A ran 0.692 to 0.960 for directed readings and at most 0.584 for undirected readings; exponent beta ran 1.021 to 1.815 for the error-gradient reading and -0.021 to 0.740 for the gated reading (5th to 95th percentile). At error 0.06 the beta ranges overlapped.", "TAME_support/simulate_stress_readings.out.json", hashlib.sha256(sim.read_bytes()).hexdigest())

    # Levin's terms, in his sense. Attribution lives in the file and in the reference.
    r = b.r
    d = b.define
    d("Dl_self", "levin_tame", "self_tame", f"As used in Levin 2022 ({r('L_self_hallmarks')}, {r('L_self_construct')}): a system with the ability to pursue goals, to own compound memories, and to serve as the locus for credit assignment, each at a scale larger than possible for any of its components alone; also a theoretical construct posited by observers and by the system itself.")
    d("Dl_goal", "levin_tame", "goal_tame", f"As used in Levin 2022 ({r('L_goals_stressors')}, {r('L_plasticity')}): a goal in the cybernetic sense, a state that a system works to reach from different starting points and despite perturbations. Levin gives no one-sentence definition; this wording is Claude's.")
    d("Dl_stress", "levin_tame", "stress_tame", f"As used in Levin 2022 ({r('L_stress_setpoint')}, {r('L_stress_variable')}): a system-level state responding to a difference between current state and a desired setpoint, driving homeostatic loops. The paper gives it more than one dynamical role; see the stress reading definitions.")
    d("Dl_cone", "levin_tame", "cognitive_light_cone_tame", f"As used in Levin 2022 ({r('L_cone')}, {r('L_cone_scope')}): a boundary to an agent's area of concern, plotting the scale of events it cares about and the states it can possibly represent or work to change, and not its sensing or effector range.")
    d("Dl_capacity", "levin_tame", "cognitive_capacity_tame", f"As used in Levin 2022 ({r('L_capacity')}): the spatial, temporal and complexity measures on the goals a Self can possibly pursue. Here 'metrics' means measures; the paper defines no distance function.")
    d("Dl_persuade", "levin_tame", "persuadability_tame", f"As used in Levin 2022 ({r('L_persuadability')}): the position of a system on a continuum of control methods, revealed by the ratio of prediction and control to the effort and knowledge that must be input, for a given way of relating to the system.")
    d("Dl_intel", "levin_tame", "intelligence_tame", f"As used in Levin 2022 ({r('L_intelligence')}): the degree of competency of navigating any space toward desirable regions while avoiding being trapped in local minima.")
    d("Dl_agency", "levin_tame", "agency_tame", f"As used in Levin 2022 ({r('L_agency')}): the properties that determine how far the optimal ways of relating to a system require progressively higher-level models of its goals, stresses, capabilities and preferences.")
    d("Dl_option", "levin_tame", "option_space_tame", f"As used in Levin 2022 ({r('L_deform')}, {r('L_virtual')}): the space of states or actions an agent navigates. The paper leaves it undefined and calls it in an important sense virtual, belonging to some agent's self-model.")

    # Claude's formal frames. They define structures and assert nothing about biology.
    d("Df_smooth", "formalization", "option_space_smooth", "Frame proposed by Claude: a smooth manifold M with a Riemannian metric g and a potential V, with dynamics dx/dt = -g^-1 grad V.", "axiom", [("M", "smooth_manifold"), ("g", "riemannian_metric"), ("V", "smooth_function")])
    d("Df_graph", "formalization", "option_space_graph", "Frame proposed by Claude: a finite graph G with positive edge costs w and a node potential V. A move goes to the neighbor with the steepest descent of V per unit cost; a node with no lower neighbor is a rest node.", "axiom", [("G", "finite_graph"), ("w", "edge_costs"), ("V", "node_function")])
    d("Df_dpot", "formalization", "deformation_potential", "A change to V with g, or G and w, held fixed.")
    d("Df_dmet", "formalization", "deformation_metric", "A change to g, or to w on existing edges, with V and the adjacency of G held fixed.")
    d("Df_dadj", "formalization", "deformation_adjacency", "A change to which pairs of states are connected in G, with V held fixed. A smooth metric has no counterpart to this except as a degenerate limit.")
    d("Df_s1", "formalization", "stress_reading_error_gradient", "Stress is a scalar error whose descent sets both direction and speed: motion points down the error and speed scales with the error.")
    d("Df_s2a", "formalization", "stress_reading_temperature", "Stress sets the size of undirected fluctuations and carries no direction.")
    d("Df_s2b", "formalization", "stress_reading_run_and_tumble", "Stress changes over time set when to keep a heading and when to re-draw it. Stress carries no direction at any instant.")
    d("Df_s3", "formalization", "stress_reading_gated_directed", "Stress is a go or stop gate. Direction comes from a separate signal, and speed does not depend on the size of the error.")
    d("Df_concern", "formalization", "cone_concern", "The set of events whose occurrence can change a given agent's stress.", slots=[("agent", "object")])
    d("Df_represent", "formalization", "cone_representation", "The set of events a given agent can encode as a goal state.", slots=[("agent", "object")])
    d("Df_reach", "formalization", "cone_reach", "The set of states a given agent can bring about from its current state despite perturbations. This is a reachable set in the control sense.", slots=[("agent", "object")])
    d("Df_detour", "formalization", "detour_excess", "For a path toward a goal and a chosen distance function d: the largest rise in d-to-goal along the path. It is undefined until d is chosen.", slots=[("path", "object"), ("d", "distance_function")])
    d("Df_A", "formalization", "step_alignment_A", "Mean cosine, over tracked intervals, between an animal's step in Procrustes shape space and the direction from its current shape to the age-matched control mean. The step uses one digitization and the direction uses an independent one.")
    d("Df_beta", "formalization", "speed_error_exponent_beta", "Slope of log step size against log distance to the age-matched control mean, pooled over tracked intervals, with both sizes taken as inner products between two independent digitizations.")

    # Imported from WM DMST with original owner and id, per the spec's import rule.
    for line in dmst_lines:
        rec = json.loads(line)
        b.ids["Dd_" + rec["term"]] = rec["id"]
    b.definitions["dmst_imported"] = [json.loads(line) for line in dmst_lines]

    c = b.claim
    # Levin's claims, as testimony. Each rests only on Levin's own passages and terms.
    c("H_self", "[LEVIN 2022] Pursuing goals is the core of being a Self; a Self also owns compound memories and is a locus of credit assignment, at a scale larger than any of its parts alone.", ["L_self_tenet", "L_self_hallmarks", "Dl_self", "Dl_goal"])
    c("H_compare", "[LEVIN 2022] Selves can be compared through the spatial, temporal and complexity measures of the goals they can possibly pursue, plotted as a cognitive light cone.", ["L_capacity", "L_cone", "L_cone_scope", "Dl_capacity", "Dl_cone"])
    c("H_stress_scope", "[LEVIN 2022] The scope of states that can stress an agent in effect defines its degree of cognitive capacity.", ["L_stress_scope", "Dl_stress", "Dl_capacity"])
    c("H_navigate", "[LEVIN 2022] Intelligence is competency at navigating any space toward desirable regions, including morphospace, transcriptional and physiological space, while avoiding local minima.", ["L_intelligence", "L_detour", "Dl_intel"])
    c("H_observer", "[LEVIN 2022] Estimates of a system's intelligence are observer-dependent.", ["L_observer", "Dl_intel"])
    c("H_deform", "[LEVIN 2022] A higher-level Self deforms the option space of lower-level Selves, so that they can follow local energy gradients and still serve the higher-level goal.", ["L_deform", "L_gradients", "Dl_option", "Dl_self"])
    c("H_geodesics", "[LEVIN 2022] An agent is integrated to the extent that it distorts the option space and the geodesics through it for its subunits, perhaps akin to matter and space in general relativity.", ["L_geodesics", "Dl_option"])
    c("H_models", "[LEVIN 2022] Agents construct internal models of their spaces, so the space being navigated is in an important sense virtual.", ["L_internal_models", "L_virtual", "Dl_option"])
    c("H_gj", "[LEVIN 2022] Gap junctions scale the Self by passing signals without marking their origin, partially erasing the mnemic boundaries between cells.", ["L_gj_metadata", "L_gj_mnemic", "Dl_self"])
    c("H_cancer", "[LEVIN 2022] Selves can scale down, as in cancer, when subunits de-couple from the network and their computational boundaries shrink.", ["L_dissociate", "Dl_self"])
    c("H_persuade", "[LEVIN 2022] Where a system lies on the continuum of persuadability is an empirical question.", ["L_persuadability", "Dl_persuade"])
    c("H_setpoint", "[LEVIN 2022] Target morphology is a rewritable setpoint: transient bioelectric changes permanently alter head number in genetically wild-type planaria.", ["L_setpoint", "L_two_head"])
    c("H_genes", "[LEVIN 2022] Prediction: significant and specific overlap between genes for morphogenesis and genes for memory and learning.", ["L_genes"])
    c("H_train", "[LEVIN 2022] Prediction, untested in the paper: morphogenesis is trainable by reward and punishment.", ["L_trainability"])

    # David's position and the prior chat's mappings.
    c("H_backbone", "[DAVID] Differential geometry is the best mathematical backbone for a formal TAME. This is David's formalization hypothesis, and it is not Levin's claim.", ["D_backbone"])
    c("H_map_state", "[DAVID] Candidate mapping, not yet tested: each problem space is a manifold, a goal is a target set or attractor, and stress is setpoint error or a gradient.", ["D_mappings", "Df_smooth"])
    c("H_map_scale", "[DAVID] Candidate mapping, not yet tested: scale-up is a coarse-graining map or fiber bundle, the light cone is a reachable set, and persuadability is control access.", ["D_mappings", "Df_reach"])

    # Named rivals to the backbone.
    c("H_rival_graph", "[CLAUDE] RIVAL backbone 'graph_geometry': discrete geometry on state graphs, such as Ollivier or Forman curvature, fits TAME's spaces better than smooth geometry.", ["D_mappings", "Df_graph"])
    c("H_rival_info", "[CLAUDE] RIVAL backbone 'information_geometry': the option space is a statistical manifold with the Fisher metric, as in active inference, which is the merger Levin names as ongoing.", ["D_mappings", "L_active_inference"])
    c("H_rival_cat", "[CLAUDE] RIVAL backbone 'category_theory': the composition of agents and the mappings between their spaces are better captured as functors than as maps of manifolds.", ["D_mappings"])

    # What formalizing shows.
    c("H_metaphor", "[CLAUDE] Levin 2022 uses geometric language (geodesics, option-space topology, deformation) and defines no metric, curvature or manifold. The word 'metrics' there means measures. So the geometric image is Levin's and any specific geometric structure is an addition.", ["L_geodesics", "L_capacity", "Df_smooth"])
    c("H_no_content", "[CLAUDE] Writing dynamics as a metric times a potential gradient has little empirical content by itself. By the Smale results that Rand et al. report, gradient-like Morse-Smale systems are already nearly of that form. The backbone earns its place only through constraints on what each level may change.", ["R_potential", "R_nearly", "H_backbone"])
    c("H_invariance", "[CLAUDE] Theorem, unchecked by any verifier. In option_space_smooth, changing g leaves the rest points of the flow and the signs of the Hessian of V unchanged, since rest points are exactly where grad V is zero. Rates and paths do change, and so can basin boundaries. Only V can move a rest point.", ["Df_smooth", "Df_dpot", "Df_dmet"])
    c("H_graph_invariance", "[CLAUDE] Theorem, unchecked by any verifier. In option_space_graph, changing positive edge costs leaves the rest nodes unchanged, because a rest node is defined only by comparing V across its neighbors. Changing adjacency can create or remove rest nodes with V fixed.", ["Df_graph", "Df_dmet", "Df_dadj"])
    c("H_smooth_buys", "[CLAUDE] The main invariance does not need smoothness, so it gives no reason to prefer smooth geometry over a graph. Smoothness adds continuous rates and curvature of paths, and it is natural for landmark shape, where Kendall shape space is a genuine manifold. It is not established for transcriptional space. Graphs add adjacency change, which is what opening and closing gap junctions literally is.", ["H_invariance", "H_graph_invariance", "H_backbone"])
    c("H_read_pot", "[CLAUDE] RIVAL reading 'deform_is_potential' of Levin's deformation claim: the higher level changes the lower level's potential, so lower-level rest points move. Supported in wording by 'follow local energy gradients'.", ["H_deform", "L_gradients", "Df_dpot"])
    c("H_read_met", "[CLAUDE] RIVAL reading 'deform_is_metric' of Levin's deformation claim: the higher level changes costs of motion, so paths and rates change while rest points stay. Supported in wording by 'the geodesics through it'.", ["H_geodesics", "L_geodesics", "Df_dmet"])
    c("H_read_adj", "[CLAUDE] RIVAL reading 'deform_is_adjacency' of Levin's deformation claim: the higher level changes which moves exist. Levin's lab's 2024 model implements stress sharing this way, as a temporary tunnel through a fixed cell.", ["H_deform", "S_tunnel", "Df_dadj"])
    c("H_deform_split", "[CLAUDE] Separating test for the deformation readings. An altered endpoint alone does not separate them, because a metric change can move basin boundaries and so change which existing rest point a start reaches. Two-headed planaria could be a rewritten rest point or a shift between attractors that already existed, which is how Levin's Figure 10 pictures morphologies. What a metric change cannot do is remove a stable rest point: starts close enough to it, in the full state including the voltage pattern, still return to it. So deform_is_metric predicts that sufficiently small injuries still restore the old form, and deform_is_potential and deform_is_adjacency allow that form to be gone.", ["H_read_pot", "H_read_met", "H_read_adj", "H_invariance", "H_setpoint"])
    c("H_stress_two", "[CLAUDE] Levin 2022 gives stress at least three dynamical roles: a quantity reduced toward a setpoint, a global 'energy' that promotes movement, and a run-and-tumble cue for when to move. These are different mechanisms. The paper does not choose among them.", ["L_stress_variable", "L_stress_free_energy", "L_stress_energy", "L_stress_tumble", "Dl_stress"])
    c("H_stress_lab", "[CLAUDE] A fourth reading comes from Levin's lab's own work: Shreesha and Levin 2024 implement stress as a binary restlessness with direction supplied by a separate distress signal, though the same paper describes stress as proportional to distance from setpoint. Vandenberg et al. 2012 propose that an organ continues to migrate until a stop signal arrives. TAME 2022 does not state this separation.", ["S_binary", "S_restless", "S_proportional", "V_stop", "H_stress_two"])
    c("H_gj_tension", "[CLAUDE] Possible hidden tension: an unlabeled signal smoothed by coupling carries less directional information as coupling rises. For linear diffusion with decay and a steady point source in 1D, at distance r the signal is largest at length constant r and its gradient is largest at r/2. So coupling that maximizes reach of a go signal exceeds coupling that maximizes directional information. Real bioelectric dynamics are nonlinear, so this is a hypothesis about them and not a result.", ["H_gj", "L_gj_metadata", "Df_s1", "Df_s3"])
    c("H_detour", "[CLAUDE] 'Temporarily getting further from its goal' is defined only relative to a chosen distance. Levin's dog going around a fence moves away in straight-line distance and moves monotonically closer in distance within the space that includes the fence. Patience as measured is partly a gap between the observer's metric and the space's own, which sharpens Levin's point that such estimates are observer-dependent.", ["L_detour", "L_internal_models", "Df_detour", "H_observer"])
    c("H_cone_three", "[CLAUDE] Levin 2022 uses 'cognitive light cone' for three sets that can differ: events that can stress the agent, events it can represent as goals, and states it can bring about. An agent working toward outcomes beyond its lifetime has concern and representation outside its reach. The caption defines the cone by concern, while the relativity analogy, a hard limit, is applied to representation. The paper does not say which set the cone is.", ["L_cone", "L_cone_scope", "L_relativity", "Df_concern", "Df_represent", "Df_reach"])
    c("H_persuade_two", "[CLAUDE] Persuadability is stated in two ways: a ratio that depends on the way of relating and the observer's knowledge, and a level the system is amenable to given its cognitive apparatus. The first is relational and the second is intrinsic. Formalizing it needs the first to be primary and the second to be derived, if it can be derived at all.", ["L_persuadability", "L_persuasion_intrinsic", "Dl_persuade"])

    # The measurement.
    c("H_protocol", "[CLAUDE] Proposed measurement, protocol v1. Track individually identified Xenopus tadpoles with perturbed craniofacial organs at about 6 stages; about 30 animals. Digitize landmarks twice independently, Procrustes-align, and use age-matched control means as the moving target. Compute step_alignment_A and speed_error_exponent_beta. Precondition: digitizing error at or below 0.03 of the initial error norm per coordinate; otherwise beta is not interpretable. Pinet et al. 2019 tracked individuals and Vandenberg et al. 2012 used landmarks, so the method is established, though no published per-animal landmark series was found.", ["P_tracked", "V_landmarks", "L_picasso", "Df_A", "Df_beta", "C_simulation"])
    A = "step_alignment_A, protocol v1"
    B = "speed_error_exponent_beta, protocol v1"
    c("P_s1_A", "[CLAUDE] RIVAL prediction 'stress_error_gradient', direction: craniofacial correction moves toward the target. Range taken from simulation only.", ["H_protocol", "H_stress_two", "Df_s1"], {"quantity": A, "min": "0.65", "max": None, "unit": "cosine"})
    c("P_s1_B", "[CLAUDE] RIVAL prediction 'stress_error_gradient', speed: step size scales with error, giving roughly exponential approach. Range taken from simulation only; the simulation estimator runs above 1 as noise rises.", ["H_protocol", "H_stress_two", "Df_s1"], {"quantity": B, "min": "1.0", "max": "1.9", "unit": "dimensionless slope"})
    c("P_s3_A", "[CLAUDE] RIVAL prediction 'stress_gated_directed', direction: correction moves toward the target, using a signal other than stress. Range taken from simulation only.", ["H_protocol", "H_stress_lab", "Df_s3"], {"quantity": A, "min": "0.65", "max": None, "unit": "cosine"})
    c("P_s3_B", "[CLAUDE] RIVAL prediction 'stress_gated_directed', speed: step size does not depend on error until arrival, giving roughly linear approach and an abrupt stop. Range taken from simulation only.", ["H_protocol", "H_stress_lab", "Df_s3"], {"quantity": B, "min": "-0.1", "max": "0.8", "unit": "dimensionless slope"})
    c("P_s2a_A", "[CLAUDE] RIVAL prediction 'stress_temperature', direction: steps show no alignment beyond the undirected ceiling. Range taken from simulation only.", ["H_protocol", "H_stress_two", "Df_s2a"], {"quantity": A, "min": None, "max": "0.60", "unit": "cosine"})
    c("P_s2b_A", "[CLAUDE] RIVAL prediction 'stress_run_and_tumble', direction: alignment stays at or below 0.60 even if each organ searches its own low-dimensional space. Range taken from simulation only.", ["H_protocol", "H_stress_two", "Df_s2b"], {"quantity": A, "min": None, "max": "0.60", "unit": "cosine"})

    # DMST and TAME: translations and rivals.
    c("T_agent", "[TRANSLATION partial] DMST 'agent' and Levin's 'Self'. Both are built on goals. DMST counts a rock as a minimal agent with one goal. Levin's Self requires goals, compound memories and credit assignment at a scale above the parts, which a rock's single goal does not meet, though Levin does allow minimal goal-directedness throughout physics.", ["Dd_agent", "Dl_self", "L_physics_goal", "L_rocks"])
    c("T_agency", "[TRANSLATION conflicting] DMST: high agency means many possible goals, a property of the system. Levin: agency is how far the optimal way of relating to the system needs higher-level models, relative to an observer; capacity is the scale of goals. Count, scale and model level can come apart.", ["Dd_agent", "Dl_agency", "Dl_capacity"])
    c("T_goal", "[TRANSLATION partial] DMST 'goal' as a desired future state matches Levin's cybernetic goal. DMST's further senses, a collection of paths or a point in twice-iterated dynamics space, have no counterpart in Levin 2022, whose goals are fixed ends reachable by varying means.", ["Dd_goal", "Dl_goal", "L_plasticity"])
    c("T_intel", "[TRANSLATION conflicting] DMST: intelligence is how correctly a world model integrates new information. Levin: competency at navigating a space. A system could navigate well with no world model in DMST's sense, and the reverse.", ["Dd_intelligence", "Dl_intel"])
    c("R_agency_count", "[DMST] RIVAL 'agency_by_goal_count': agency ranks with the number of possible goals. Predicts that many small independent goals outrank few large ones. Rival to 'agency_by_goal_scale'. No measurement yet separates them, because neither goal count nor goal scale has a measurement procedure.", ["Dd_agent", "T_agency"])
    c("R_agency_scale", "[LEVIN 2022 as rival] RIVAL 'agency_by_goal_scale': cognitive capacity ranks with the spatial, temporal and complexity scale of pursuable goals. Rival to 'agency_by_goal_count'.", ["L_capacity", "Dl_capacity", "T_agency"])
    c("R_no_bayes", "[DMST] RIVAL 'no_bayesian_layer': a formal TAME should be state-space and field based with no Bayesian layer, starting from a metric. Rival to 'merge_active_inference'. No separating prediction is stated yet.", ["D_no_bayes", "H_backbone"])
    c("R_active", "[LEVIN 2022 as rival] RIVAL 'merge_active_inference': TAME's development includes merging with active inference. Rival to 'no_bayesian_layer'.", ["L_active_inference"])


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1])
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} already has content; WMFS records are append-only")
    b = Builder(sys.argv[2])
    wanted = ("agent", "goal", "intelligence")
    lines = [
        line.rstrip("\n")
        for line in (ROOT / "DMST_WM/definitions/dmst.jsonl").read_text(encoding="utf-8").splitlines(True)
        if json.loads(line)["term"] in wanted
    ]
    if len(lines) != 3:
        raise SystemExit("expected three DMST definitions")
    build(b, lines)

    (out / "definitions").mkdir(parents=True)
    (out / "wmfs.json").write_text(json.dumps({"format": "0.1", "name": "WM TAME", "owner": OWNER}, indent=2) + "\n", encoding="utf-8")
    dump = lambda rows: "".join(canonical(row).decode("utf-8") + "\n" for row in rows)
    for group, rows in b.definitions.items():
        (out / "definitions" / f"{group}.jsonl").write_text(dump(rows), encoding="utf-8")
    (out / "hypotheses.jsonl").write_text(dump(b.hypotheses), encoding="utf-8")
    (out / "observations.jsonl").write_text(dump(b.observations), encoding="utf-8")
    (out / "archived-ids.txt").write_text("", encoding="utf-8")

    missing = [(k, s) for k, s, found in b.quote_report if not all(found)]
    print(f"quotes checked against hashed source: {len(b.quote_report)}")
    print(f"quotes not also found in the second extraction: {missing}")
    print(f"observations {len(b.observations)}, hypotheses {len(b.hypotheses)}, definitions {sum(map(len, b.definitions.values()))}")


if __name__ == "__main__":
    main()
