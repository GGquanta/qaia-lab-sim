"""Pluggable Ising / QUBO solvers. Backends are not architecturally locked."""

from qaia_lab_sim.solvers.baselines import louvain_partition, pulp_uc_optimal
from qaia_lab_sim.solvers.registry import available_solvers, get_solver, solve_ising, solve_qubo
from qaia_lab_sim.solvers.types import SolveResult

__all__ = [
    "SolveResult",
    "available_solvers",
    "get_solver",
    "louvain_partition",
    "pulp_uc_optimal",
    "solve_ising",
    "solve_qubo",
]
