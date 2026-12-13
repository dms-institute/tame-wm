"""Setup checks for the GRN test. None of these look at the RCD-memory relationship."""
from __future__ import annotations

import sys
from pathlib import Path

import networkx as nx
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract_graphs  # noqa: E402
import outcomes  # noqa: E402
import rcd  # noqa: E402


def test_extraction_reproduces_authors_degrees():
    ok, total, report = extract_graphs.validate(extract_graphs.load_models())
    assert ok == total, "\n".join(report)


def test_memory_file_matches_paper_text():
    ok, msg = outcomes.check_against_paper()
    assert ok, msg


def test_whole_name_matching():
    e = ["reaction_React1 + reaction_React10"]
    r = ["k*x(1)"] + ["0"] * 9 + ["k*x(2)"]
    names = [f"reaction_React{i}" for i in range(11)]
    names = names[1:2] + ["reaction_React_unused"] * 9 + names[10:11]
    assert extract_graphs.edges_for(e, r, names) == [(0, 0), (1, 0)]


def test_rcd_by_hand():
    # chain 0 -> 1 -> 2: one unlinked pair (0, 2), one path of length 2 -> RC = 1/4; N + E = 5
    assert rcd.rcd(3, [(0, 1), (1, 2)]) == pytest.approx(0.25 / 5)
    # undirected: the pair counts once
    assert rcd.rcd(3, [(0, 1), (1, 2)], rcd.RCDParams(directed=False)) == pytest.approx(0.25 / 5)
    # directed triangle: every pair has an edge one way, so nothing is unlinked under "either";
    # under "forward" the pairs (1,0), (2,1), (0,2) each have one path of length 2
    assert rcd.rcd(3, [(0, 1), (1, 2), (2, 0)]) == pytest.approx(0.0)
    assert rcd.rcd(3, [(0, 1), (1, 2), (2, 0)], rcd.RCDParams(linked="forward")) == pytest.approx(0.75 / 6)
    # self-loops: ignored on paths, excluded from the denominator by default
    assert rcd.rcd(3, [(0, 1), (1, 2), (1, 1)]) == pytest.approx(0.25 / 5)
    assert rcd.rcd(3, [(0, 1), (1, 2), (1, 1)], rcd.RCDParams(self_loops=True)) == pytest.approx(0.25 / 6)
    # lmax cuts long paths: chain of 4 nodes, lmax=2 keeps only the two length-2 paths
    assert rcd.rcd(4, [(0, 1), (1, 2), (2, 3)], rcd.RCDParams(lmax=2)) == pytest.approx(0.5 / 7)


def test_path_counts_against_networkx():
    G = nx.gnp_random_graph(9, 0.35, seed=4, directed=True)
    pc = rcd.path_counts(G, 5)
    for s in G:
        for t in G:
            if s == t:
                continue
            want = [0] * 6
            for path in nx.all_simple_paths(G, s, t, cutoff=5):
                want[len(path) - 1] += 1
            got = list(pc.get((s, t), [0] * 6))
            assert got == want


def test_c_d_by_hand():
    # chain 0 -> 1 -> 2, lmax_cd=2: k=1 reach sets {1},{2},{} ; k=2 {2},{},{} -> 3 / 5
    assert rcd.c_d(3, [(0, 1), (1, 2)], rcd.RCDParams(lmax_cd=2)) == pytest.approx(3 / 5)
