"""Micro unit-commitment QUBO encoder for power-system experiments."""

from __future__ import annotations

import numpy as np


def build_uc_qubo(
    load: np.ndarray,
    renewable: np.ndarray,
    unit_pmax: np.ndarray,
    unit_cost_on: np.ndarray,
    unit_cost_mw: np.ndarray,
    lambda_balance: float = 10.0,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Build QUBO for thermal unit on/off over periods.

    Variables x[i, t] are flattened as index i * T + t.
    Power-balance inequalities are soft-encoded via unbalanced penalization.
    """
    n_units, n_periods = len(unit_pmax), len(load)
    n = n_units * n_periods
    h = np.zeros(n)
    Q = np.zeros((n, n))

    for i in range(n_units):
        for t in range(n_periods):
            idx = i * n_periods + t
            h[idx] += unit_cost_on[i] + unit_cost_mw[i] * unit_pmax[i] * 0.5

    for t in range(n_periods):
        target = load[t] - renewable[t]
        indices = [i * n_periods + t for i in range(n_units)]
        coeffs = unit_pmax.copy()
        for a, ia in enumerate(indices):
            for b, ib in enumerate(indices):
                Q[ia, ib] += lambda_balance * coeffs[a] * coeffs[b]
            h[ia] += -2 * lambda_balance * target * coeffs[a]

    return h, Q


def decode_uc(x: np.ndarray, n_units: int, n_periods: int) -> np.ndarray:
    return x.reshape(n_units, n_periods)


def power_balance_gap(
    schedule: np.ndarray,
    load: np.ndarray,
    renewable: np.ndarray,
    unit_pmax: np.ndarray,
) -> float:
    gaps = []
    for t in range(len(load)):
        supply = renewable[t] + (schedule[:, t] * unit_pmax).sum()
        gaps.append(abs(supply - load[t]) / max(load[t], 1e-6))
    return float(max(gaps))


def total_cost(
    schedule: np.ndarray,
    unit_cost_on: np.ndarray,
    unit_cost_mw: np.ndarray,
    unit_pmax: np.ndarray,
) -> float:
    cost = 0.0
    n_units, n_periods = schedule.shape
    for i in range(n_units):
        for t in range(n_periods):
            if schedule[i, t] > 0.5:
                cost += unit_cost_on[i] + unit_cost_mw[i] * unit_pmax[i]
    return float(cost)
