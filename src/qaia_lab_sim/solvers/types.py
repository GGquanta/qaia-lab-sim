"""Shared solver result types."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class SolveResult:
    spins: np.ndarray
    binary: np.ndarray
    energy: float
    elapsed_ms: float
    solver: str
    backend_note: str = ""
