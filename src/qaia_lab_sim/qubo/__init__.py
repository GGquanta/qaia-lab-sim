"""QUBO / Ising encoding utilities and scenario encoders."""

from __future__ import annotations

import numpy as np

from qaia_lab_sim.qubo.modularity import (
    build_similarity_graph,
    convoy_f1,
    modularity_ising,
    modularity_score,
    partition_from_spins,
)
from qaia_lab_sim.qubo.renewable_dispatch import (
    build_renewable_dispatch_qubo,
    decode_dispatch,
    dispatch_balance_gap,
    dispatch_cost,
)
from qaia_lab_sim.qubo.unit_commitment import (
    build_uc_qubo,
    decode_uc,
    power_balance_gap,
    total_cost,
)

__all__ = [
    "binary_to_spins",
    "build_renewable_dispatch_qubo",
    "build_similarity_graph",
    "build_uc_qubo",
    "convoy_f1",
    "decode_dispatch",
    "decode_uc",
    "dispatch_balance_gap",
    "dispatch_cost",
    "ising_energy",
    "modularity_ising",
    "modularity_score",
    "partition_from_spins",
    "power_balance_gap",
    "qubo_energy",
    "qubo_to_ising",
    "spins_to_binary",
    "total_cost",
    "validate_ising_matrix",
]


def qubo_to_ising(h: np.ndarray, Q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Convert QUBO min x'Qx + h'x to Ising with sigma in {-1,+1}, x=(1-sigma)/2."""
    n = len(h)
    J = np.zeros((n, n))
    hi = np.zeros(n)
    for i in range(n):
        hi[i] = h[i] / 2 + Q[i, i] / 4
        for j in range(i + 1, n):
            J[i, j] = Q[i, j] / 4
            J[j, i] = J[i, j]
            hi[i] += Q[i, j] / 4
            hi[j] += Q[i, j] / 4
    return J, hi


def ising_energy(spins: np.ndarray, J: np.ndarray, h: np.ndarray | None = None) -> float:
    s = spins.astype(float)
    e = -0.5 * float(s @ J @ s)
    if h is not None:
        e -= float(h @ s)
    return e


def qubo_energy(x: np.ndarray, h: np.ndarray, Q: np.ndarray) -> float:
    return float(h @ x + x @ Q @ x)


def spins_to_binary(spins: np.ndarray) -> np.ndarray:
    return ((1 - spins) / 2).astype(int)


def binary_to_spins(x: np.ndarray) -> np.ndarray:
    return (1 - 2 * x).astype(int)


def validate_ising_matrix(J: np.ndarray) -> None:
    if J.shape[0] != J.shape[1]:
        raise ValueError("J must be square")
    if not np.allclose(J, J.T, atol=1e-8):
        raise ValueError("J must be symmetric")
    if not np.allclose(np.diag(J), 0, atol=1e-8):
        raise ValueError("J diagonal must be zero")
