"""Optional SimCIM backend (MindSpore Quantum). Not a hard dependency."""

from __future__ import annotations

import numpy as np

from qaia_lab_sim.solvers.numpy_cim import solve_numpy_cim


def simcim_available() -> bool:
    try:
        from mindquantum.algorithm.qaia import SimCIM  # noqa: F401

        return True
    except Exception:
        return False


def _cuda_available() -> bool:
    try:
        import torch

        return bool(torch.cuda.is_available())
    except Exception:
        return False


def solve_simcim(
    J: np.ndarray,
    h: np.ndarray,
    n_iter: int = 1000,
    batch_size: int = 8,
    backend: str = "gpu-float32",
) -> tuple[np.ndarray, str]:
    """
    Attempt SimCIM; fall back to NumPy CIM-like dynamics with an explanatory note.

    Recommended research path when MindSpore Quantum + CUDA are available.
    Framework choice remains replaceable via the solver registry.
    """
    try:
        from mindquantum.algorithm.qaia import SimCIM

        use_gpu = backend.startswith("gpu") and _cuda_available()
        be = "gpu-float32" if use_gpu else "cpu-float32"
        sol = SimCIM(J, h=h, batch_size=batch_size, n_iter=n_iter, backend=be)
        sol.update()
        spins = np.sign(sol.x[:, 0]).astype(int)
        spins[spins == 0] = 1
        return spins, f"simcim:{be}"
    except Exception as exc:
        spins = solve_numpy_cim(J, h, n_iter=min(n_iter, 400), batch_size=min(batch_size, 4))
        return spins, f"simcim-unavailable→numpy_cim ({exc.__class__.__name__})"
