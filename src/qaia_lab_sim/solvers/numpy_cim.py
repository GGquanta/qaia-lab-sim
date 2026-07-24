"""Lightweight coherent-Ising-machine-like dynamics on NumPy."""

from __future__ import annotations

import numpy as np

from qaia_lab_sim.qubo import ising_energy


def solve_numpy_cim(
    J: np.ndarray,
    h: np.ndarray,
    n_iter: int = 400,
    batch_size: int = 4,
    seed: int = 42,
) -> np.ndarray:
    n = J.shape[0]
    best_e = float("inf")
    best_s = np.ones(n, dtype=int)
    rng = np.random.default_rng(seed)
    schedule = np.tanh(np.linspace(-3, 3, n_iter)) - 1
    for _ in range(batch_size):
        x = rng.normal(0, 0.1, n)
        dx = np.zeros(n)
        pt = 6.5
        for step in range(n_iter):
            pump = schedule[step] * pt
            new_dc = (-(1 + pump) * x + (J @ x + h)) * 0.01
            new_dc += rng.normal(0, 0.03, n)
            dx = 0.9 * dx + 0.1 * new_dc
            candidate = x + dx
            mask = np.abs(candidate) <= 1.0
            x = np.where(mask, candidate, x)
        spins = np.sign(x)
        spins[spins == 0] = 1
        e = ising_energy(spins, J, h)
        if e < best_e:
            best_e = e
            best_s = spins.copy()
    return best_s.astype(int)
