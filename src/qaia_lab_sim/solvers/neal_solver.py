"""Simulated annealing baseline via dwave-neal (with numpy SA fallback)."""

from __future__ import annotations

import numpy as np

from qaia_lab_sim.qubo import ising_energy


def solve_neal(
    J: np.ndarray,
    h: np.ndarray,
    num_reads: int = 50,
    num_sweeps: int = 500,
) -> np.ndarray:
    try:
        import neal

        sampler = neal.SimulatedAnnealingSampler()
        sampleset = sampler.sample_ising(h, J, num_reads=num_reads, num_sweeps=num_sweeps)
        best = sampleset.first.sample
        n = J.shape[0]
        return np.array([best[i] for i in range(n)], dtype=int)
    except Exception:
        return solve_numpy_sa(J, h, n_iter=max(num_sweeps, 500))


def solve_numpy_sa(J: np.ndarray, h: np.ndarray, n_iter: int = 2000, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = J.shape[0]
    spins = np.where(rng.random(n) > 0.5, 1, -1)
    e = ising_energy(spins, J, h)
    for t in range(n_iter):
        i = int(rng.integers(0, n))
        spins[i] *= -1
        e2 = ising_energy(spins, J, h)
        temperature = 1.0 - t / n_iter
        if e2 < e or rng.random() < np.exp(-(e2 - e) / max(temperature, 1e-6)):
            e = e2
        else:
            spins[i] *= -1
    return spins.astype(int)
