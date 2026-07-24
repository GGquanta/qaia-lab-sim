"""Solver registry: recommended defaults are documented, never hard-locked."""

from __future__ import annotations

import time
from typing import Any, Callable, Protocol

import numpy as np

from qaia_lab_sim.qubo import (
    ising_energy,
    qubo_energy,
    qubo_to_ising,
    spins_to_binary,
    validate_ising_matrix,
)
from qaia_lab_sim.solvers.neal_solver import solve_neal
from qaia_lab_sim.solvers.numpy_cim import solve_numpy_cim
from qaia_lab_sim.solvers.simcim import solve_simcim
from qaia_lab_sim.solvers.types import SolveResult


class IsingSolver(Protocol):
    def __call__(self, J: np.ndarray, h: np.ndarray, **params: Any) -> tuple[np.ndarray, str]:
        ...


def _wrap_neal(J: np.ndarray, h: np.ndarray, **params: Any) -> tuple[np.ndarray, str]:
    spins = solve_neal(
        J,
        h,
        num_reads=int(params.get("num_reads", 50)),
        num_sweeps=int(params.get("num_sweeps", 500)),
    )
    return spins, "neal"


def _wrap_numpy_cim(J: np.ndarray, h: np.ndarray, **params: Any) -> tuple[np.ndarray, str]:
    spins = solve_numpy_cim(
        J,
        h,
        n_iter=int(params.get("n_iter", 400)),
        batch_size=int(params.get("batch_size", 4)),
        seed=int(params.get("seed", 42)),
    )
    return spins, "numpy_cim"


def _wrap_simcim(J: np.ndarray, h: np.ndarray, **params: Any) -> tuple[np.ndarray, str]:
    return solve_simcim(
        J,
        h,
        n_iter=int(params.get("n_iter", 1000)),
        batch_size=int(params.get("batch_size", 8)),
        backend=str(params.get("backend", "gpu-float32")),
    )


_REGISTRY: dict[str, Callable[..., tuple[np.ndarray, str]]] = {
    "neal": _wrap_neal,
    "numpy_cim": _wrap_numpy_cim,
    "simcim": _wrap_simcim,
}


def available_solvers() -> list[str]:
    return sorted(_REGISTRY.keys())


def get_solver(name: str) -> Callable[..., tuple[np.ndarray, str]]:
    if name not in _REGISTRY:
        known = ", ".join(available_solvers())
        raise KeyError(f"Unknown solver '{name}'. Registered: {known}")
    return _REGISTRY[name]


def register_solver(name: str, fn: Callable[..., tuple[np.ndarray, str]]) -> None:
    """Allow collaborators to plug in alternative QAIA / classical backends."""
    _REGISTRY[name] = fn


def solve_ising(
    J: np.ndarray,
    h: np.ndarray | None = None,
    solver: str = "neal",
    **params: Any,
) -> SolveResult:
    validate_ising_matrix(J)
    h_vec = h if h is not None else np.zeros(J.shape[0])
    fn = get_solver(solver)
    t0 = time.perf_counter()
    spins, note = fn(J, h_vec, **params)
    elapsed = (time.perf_counter() - t0) * 1000
    return SolveResult(
        spins=spins,
        binary=spins_to_binary(spins),
        energy=ising_energy(spins, J, h_vec),
        elapsed_ms=elapsed,
        solver=solver,
        backend_note=note,
    )


def solve_qubo(
    h: np.ndarray,
    Q: np.ndarray,
    solver: str = "neal",
    **params: Any,
) -> SolveResult:
    J, hi = qubo_to_ising(h, Q)
    res = solve_ising(J, hi, solver=solver, **params)
    res.energy = qubo_energy(res.binary, h, Q)
    return res
