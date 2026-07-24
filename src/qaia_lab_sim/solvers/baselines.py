"""Classical baselines used for controlled comparisons."""

from __future__ import annotations

import time

import community as community_louvain
import networkx as nx
import numpy as np
import pulp

from qaia_lab_sim.qubo.unit_commitment import total_cost


def louvain_partition(g: nx.Graph) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    part = community_louvain.best_partition(g, weight="weight")
    elapsed = (time.perf_counter() - t0) * 1000
    labels = np.array([part[n] for n in g.nodes()])
    return labels, elapsed


def pulp_uc_optimal(
    load: np.ndarray,
    renewable: np.ndarray,
    unit_pmax: np.ndarray,
    unit_cost_on: np.ndarray,
    unit_cost_mw: np.ndarray,
) -> tuple[np.ndarray, float, float]:
    n_units, n_periods = len(unit_pmax), len(load)
    prob = pulp.LpProblem("UC", pulp.LpMinimize)
    u = pulp.LpVariable.dicts(
        "u",
        ((i, t) for i in range(n_units) for t in range(n_periods)),
        cat="Binary",
    )
    prob += pulp.lpSum(
        unit_cost_on[i] * u[i, t] + unit_cost_mw[i] * unit_pmax[i] * u[i, t]
        for i in range(n_units)
        for t in range(n_periods)
    )
    for t in range(n_periods):
        prob += (
            pulp.lpSum(unit_pmax[i] * u[i, t] for i in range(n_units)) + renewable[t] >= load[t],
            f"balance_{t}",
        )
    t0 = time.perf_counter()
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    elapsed = (time.perf_counter() - t0) * 1000
    sched = np.zeros((n_units, n_periods))
    for i in range(n_units):
        for t in range(n_periods):
            sched[i, t] = pulp.value(u[i, t]) or 0.0
    return sched, total_cost(sched, unit_cost_on, unit_cost_mw, unit_pmax), elapsed
