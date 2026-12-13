"""Rebuild the 35 BioModels regulatory graphs used by Biswas, Clawson & Levin 2022.

Source: third_party/GRN_ODE/forST.mat (the authors' repo, commit aaa60c3), which stores,
for each model, the ODE right-hand side of every species (xdot(i) = ...), the reaction
names and the reaction rate laws.

Edge rule, same as the authors' Get_S_T_from_Expr.m: s -> t whenever x(s) appears in
t's right-hand side, either directly or inside the rate law of a reaction that t's
right-hand side references. So every species in a rate law that changes t counts as
a regulator of t, including t itself (self-loop).

One deviation is a flag. MATLAB's contains(expr, "reaction_React1") also matches
"reaction_React10", "reaction_React11" and so on, which adds spurious edges. The default
here matches whole names only. --matlab-contains reproduces the authors' behaviour, and
validate() uses it to check this script against their saved degrees (Degree_BioModel.mat).

Output: graphs.json, {model_id (1-based): {"n": N, "edges": [[s, t], ...]}} with 0-based nodes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TP = HERE.parent / "third_party" / "GRN_ODE"
XREF = re.compile(r"x\((\d+)\)")


def _strings(arr):
    return [str(s) for s in np.asarray(arr).ravel()]


def load_models():
    from matio import load_from_mat
    m = load_from_mat(str(TP / "forST.mat"))
    expr, reac, names = (m[k].ravel() for k in ("Bin_Expr", "Bin_Reac", "Bin_Reac_name"))
    return [(_strings(e), _strings(r), _strings(nm)) for e, r, nm in zip(expr, reac, names)]


def edges_for(expressions, reactions, reac_names, matlab_contains=False):
    edges = []
    for t, rhs in enumerate(expressions):
        srcs = {int(s) for s in XREF.findall(rhs)}
        for k, name in enumerate(reac_names):
            hit = (name in rhs) if matlab_contains else re.search(rf"{re.escape(name)}(?!\w)", rhs)
            if hit and k < len(reactions):
                srcs |= {int(s) for s in XREF.findall(reactions[k])}
        edges += [(s - 1, t) for s in sorted(srcs)]  # MATLAB 1-based -> 0-based
    return edges


def matlab_degree(n, edges):
    """degree(graph(S,T)) as in MATLAB: undirected, duplicate edges collapsed by unique(),
    but (s,t) and (t,s) both kept as separate edges; a self-loop adds 2."""
    deg = Counter()
    for s, t in edges:
        deg[s] += 1
        deg[t] += 1
    return [deg[i] for i in range(n)]


def validate(models):
    from scipy.io import loadmat
    saved = loadmat(str(TP / "Degree_BioModel.mat"), simplify_cells=True)["Bin_Degree"]
    nsp = loadmat(str(TP / "numSp.mat"), simplify_cells=True)["Bin_numSp"]
    ok = 0
    report = []
    for j, (e, r, nm) in enumerate(models):
        n = len(e)
        mine = matlab_degree(n, edges_for(e, r, nm, matlab_contains=True))
        theirs = list(np.atleast_1d(saved[j]).astype(int))
        good = (n == int(nsp[j])) and mine[: len(theirs)] == theirs
        ok += good
        if not good:
            report.append(f"  model {j + 1}: n={n} (numSp {int(nsp[j])}); degree mine {mine} vs saved {theirs}")
    return ok, len(models), report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default=str(HERE / "graphs.json"))
    p.add_argument("--matlab-contains", action="store_true")
    p.add_argument("--validate", action="store_true")
    a = p.parse_args(argv)
    models = load_models()
    if a.validate:
        ok, total, report = validate(models)
        print(f"degree check against Degree_BioModel.mat (authors' substring matching): {ok}/{total} match")
        print("\n".join(report))
    out = {}
    for j, (e, r, nm) in enumerate(models):
        edges = edges_for(e, r, nm, matlab_contains=a.matlab_contains)
        out[j + 1] = {"n": len(e), "edges": sorted(set(edges))}
    Path(a.out).write_text(json.dumps(out))
    print(f"wrote {a.out} ({len(out)} models, {'MATLAB substring' if a.matlab_contains else 'whole-name'} matching)")


if __name__ == "__main__":
    main()
