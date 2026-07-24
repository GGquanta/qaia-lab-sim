"""Modularity-based community QUBO for multi-vehicle similarity graphs."""

from __future__ import annotations

import networkx as nx
import numpy as np


def build_similarity_graph(
    positions: np.ndarray,
    speeds: np.ndarray,
    headings: np.ndarray,
    threshold: float = 0.35,
) -> nx.Graph:
    """Build a weighted undirected graph from vehicle kinematics."""
    n = len(speeds)
    g = nx.Graph()
    g.add_nodes_from(range(n))
    speed_scale = max(float(speeds.max()), 1.0) + 1e-6
    for i in range(n):
        for j in range(i + 1, n):
            dv = abs(speeds[i] - speeds[j]) / speed_scale
            dh = abs(headings[i] - headings[j])
            dh = min(dh, 360 - dh) / 180.0
            dist = float(np.linalg.norm(positions[i] - positions[j]))
            sim = 0.4 * (1 - min(dv, 1.0)) + 0.35 * (1 - dh) + 0.25 * np.exp(-dist / 50.0)
            if sim >= threshold:
                g.add_edge(i, j, weight=float(sim))
    return g


def modularity_ising(g: nx.Graph, lam: float = 2.0) -> tuple[np.ndarray, np.ndarray]:
    """
    Two-community modularity maximization encoded as Ising minimization.

    Encoding follows the common modularity → Ising pattern used in quantum
    annealing inspired graph partitioning literature.
    """
    nodes = list(g.nodes())
    n = len(nodes)
    if n == 0:
        return np.zeros((0, 0)), np.zeros(0)
    idx = {nodes[i]: i for i in range(n)}
    m = sum(d.get("weight", 1.0) for _, _, d in g.edges(data=True))
    if m == 0:
        return np.zeros((n, n)), np.full(n, lam)

    k = np.zeros(n)
    for u, v, d in g.edges(data=True):
        w = float(d.get("weight", 1.0))
        k[idx[u]] += w
        k[idx[v]] += w

    J = np.zeros((n, n))
    h = np.full(n, lam)
    for u, v, d in g.edges(data=True):
        w = float(d.get("weight", 1.0))
        i, j = idx[u], idx[v]
        J[i, j] -= w / (2 * m)
        J[j, i] = J[i, j]
    return J, h


def partition_from_spins(spins: np.ndarray) -> np.ndarray:
    return (spins < 0).astype(int)


def modularity_score(g: nx.Graph, labels: np.ndarray) -> float:
    if g.number_of_edges() == 0:
        return 0.0
    comm_map: dict[int, set[int]] = {}
    for i, node in enumerate(g.nodes()):
        comm_map.setdefault(int(labels[i]), set()).add(int(node))
    return float(nx.algorithms.community.modularity(g, list(comm_map.values())))


def convoy_f1(true_convoy: set[int], detected: set[int]) -> dict[str, float]:
    if not true_convoy and not detected:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    tp = len(true_convoy & detected)
    prec = tp / len(detected) if detected else 0.0
    rec = tp / len(true_convoy) if true_convoy else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    return {"precision": prec, "recall": rec, "f1": f1}
