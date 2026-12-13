"""RCD and baseline graph measures for the regulatory graphs.

RCD, current definition (DMST_WM record sha256:15592efd...):
  RCD = RC / (number of points + number of relations)
  RC  = sum over pairs not directly linked of sum over simple paths between them,
        each weighted 1/L^2 by its length L, with a cutoff around 6 steps.

Choices the definition leaves open. Each one is a parameter, and the defaults are marked.
They should be fixed in PREDICTIONS.md before the analysis runs:
  directed      paths follow edge direction (default True; regulation is directed)
  linked        "directly linked" means an edge in either direction (default "either"),
                or only s -> t ("forward")
  lmax          path-length cutoff (default 6)
  self_loops    whether self-loops count as relations in the denominator (default False;
                they never lie on a simple path between two different nodes)
  scope         "global": one value for the whole graph (default);
                "local_mean": mean over nodes of RCD on the radius-2 neighbourhood

Alternative definition C_D (DMST_WM record sha256:f34cdea4...), also computed:
  C_D = sum over entities i, k = 1..lmax_cd of n(R^k(E_i)), divided by (entities + relations),
  where n(R^k(E_i)) is read as the number of distinct nodes reachable from i by a walk of
  exactly k steps (lmax_cd default 4).
"""
from __future__ import annotations

from dataclasses import dataclass

import networkx as nx
import numpy as np


@dataclass(frozen=True)
class RCDParams:
    directed: bool = True
    linked: str = "either"   # "either" | "forward"
    lmax: int = 6
    self_loops: bool = False
    scope: str = "global"    # "global" | "local_mean"
    lmax_cd: int = 4


def _graph(n, edges, directed):
    G = nx.DiGraph() if directed else nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)
    return G


def path_counts(G: nx.Graph, lmax: int) -> dict[tuple[int, int], np.ndarray]:
    """counts[(s, t)][L] = number of simple paths s -> t of length L (1 <= L <= lmax)."""
    nodes = list(G.nodes)
    idx = {v: i for i, v in enumerate(nodes)}
    succ = [[idx[w] for w in G.neighbors(v) if w != v] for v in nodes]
    out: dict[tuple[int, int], np.ndarray] = {}
    for s in range(len(nodes)):
        acc = np.zeros((len(nodes), lmax + 1), dtype=np.int64)
        stack = [(s, 1 << s, 0, iter(succ[s]))]
        while stack:
            v, mask, depth, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                stack.pop()
                continue
            if mask >> nxt & 1:
                continue
            acc[nxt, depth + 1] += 1
            if depth + 1 < lmax:
                stack.append((nxt, mask | (1 << nxt), depth + 1, iter(succ[nxt])))
        for t in np.nonzero(acc.sum(1))[0]:
            out[(nodes[s], nodes[int(t)])] = acc[t]
    return out


def _rcd_on(G: nx.Graph, p: RCDParams) -> float:
    n = G.number_of_nodes()
    loops = nx.number_of_selfloops(G)
    m = G.number_of_edges() - (0 if p.self_loops else loops)
    if n + m == 0:
        return 0.0
    w = np.array([0.0] + [1.0 / L**2 for L in range(1, p.lmax + 1)])
    rc = 0.0
    for (s, t), c in path_counts(G, p.lmax).items():
        if s == t or (not G.is_directed() and s > t):  # undirected: each pair once
            continue
        if G.has_edge(s, t) or (p.linked == "either" and G.is_directed() and G.has_edge(t, s)):
            continue
        rc += float(c @ w)
    return rc / (n + m)


def rcd(n, edges, p: RCDParams = RCDParams()) -> float:
    G = _graph(n, edges, p.directed)
    if p.scope == "global":
        return _rcd_on(G, p)
    U = G.to_undirected(as_view=True) if G.is_directed() else G
    vals = [_rcd_on(G.subgraph(nx.single_source_shortest_path_length(U, v, cutoff=2)), p) for v in G]
    return float(np.mean(vals)) if vals else 0.0


def c_d(n, edges, p: RCDParams = RCDParams()) -> float:
    G = _graph(n, edges, p.directed)
    m = G.number_of_edges() - (0 if p.self_loops else nx.number_of_selfloops(G))
    if n + m == 0:
        return 0.0
    A = nx.to_numpy_array(G, nodelist=range(n)) > 0
    total, Ak = 0, np.eye(n, dtype=bool)
    for _ in range(p.lmax_cd):
        Ak = (Ak.astype(int) @ A.astype(int)) > 0
        total += int(Ak.sum())
    return total / (n + m)


def baselines(n, edges, p: RCDParams = RCDParams()) -> dict[str, float]:
    """Measures that RCD has to beat."""
    G = _graph(n, edges, True)
    loops = nx.number_of_selfloops(G)
    m = G.number_of_edges()
    Gp = _graph(n, [(s, t) for s, t in edges if s != t], p.directed)
    pc = path_counts(Gp, p.lmax)
    raw_paths = sum(int(c[2:].sum()) for (s, t), c in pc.items() if s != t)
    cycles = sum(1 for _ in nx.simple_cycles(nx.DiGraph([(s, t) for s, t in edges if s != t]),
                                             length_bound=p.lmax)) if m - loops else 0
    return {
        "n_nodes": n,
        "n_edges": m - loops,
        "n_self_loops": loops,
        "density": (m - loops) / (n * (n - 1)) if n > 1 else 0.0,
        "mean_degree": 2 * (m - loops) / n if n else 0.0,
        "n_cycles_le_lmax": cycles,
        "largest_scc": max((len(c) for c in nx.strongly_connected_components(G)), default=0),
        "raw_paths_2_to_lmax": raw_paths,
    }
