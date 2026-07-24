"""Renewable-driven microgrid dispatch QUBO with discrete storage actions."""

from __future__ import annotations

import numpy as np


def build_renewable_dispatch_qubo(
    load: np.ndarray,
    renewable_forecast: np.ndarray,
    unit_pmax: np.ndarray,
    unit_cost_on: np.ndarray,
    storage_power: float,
    storage_cost: float,
    lambda_balance: float = 12.0,
    uncertainty_scale: float = 0.15,
) -> tuple[np.ndarray, np.ndarray, dict]:
    """
    Encode thermal commitment plus charge/discharge binaries under forecast uncertainty.

    Variable layout (flattened):
    - thermal on/off: n_units * T
    - storage charge: T
    - storage discharge: T
    """
    n_units = len(unit_pmax)
    n_periods = len(load)
    n_thermal = n_units * n_periods
    n = n_thermal + 2 * n_periods
    h = np.zeros(n)
    Q = np.zeros((n, n))

    # Conservative renewable under uncertainty band.
    renewable = renewable_forecast * (1.0 - uncertainty_scale)

    for i in range(n_units):
        for t in range(n_periods):
            idx = i * n_periods + t
            h[idx] += unit_cost_on[i] + 0.5 * unit_pmax[i]

    for t in range(n_periods):
        charge_idx = n_thermal + t
        discharge_idx = n_thermal + n_periods + t
        h[charge_idx] += storage_cost
        h[discharge_idx] += 0.5 * storage_cost
        # Soft mutual exclusion: charge + discharge ≈ 0/1
        Q[charge_idx, discharge_idx] += 8.0 * lambda_balance
        Q[discharge_idx, charge_idx] = Q[charge_idx, discharge_idx]

    for t in range(n_periods):
        # supply ≈ thermal + renewable + discharge - charge
        target = load[t] - renewable[t]
        thermal_idx = [i * n_periods + t for i in range(n_units)]
        charge_idx = n_thermal + t
        discharge_idx = n_thermal + n_periods + t
        coeffs = list(unit_pmax) + [-storage_power, storage_power]
        indices = thermal_idx + [charge_idx, discharge_idx]
        for a, ia in enumerate(indices):
            for b, ib in enumerate(indices):
                Q[ia, ib] += lambda_balance * coeffs[a] * coeffs[b]
            h[ia] += -2 * lambda_balance * target * coeffs[a]

    meta = {
        "n_units": n_units,
        "n_periods": n_periods,
        "n_thermal": n_thermal,
        "storage_power": storage_power,
        "renewable_used": renewable.tolist(),
    }
    return h, Q, meta


def decode_dispatch(x: np.ndarray, n_units: int, n_periods: int) -> dict[str, np.ndarray]:
    n_thermal = n_units * n_periods
    thermal = x[:n_thermal].reshape(n_units, n_periods)
    charge = x[n_thermal : n_thermal + n_periods]
    discharge = x[n_thermal + n_periods : n_thermal + 2 * n_periods]
    return {"thermal": thermal, "charge": charge, "discharge": discharge}


def dispatch_balance_gap(
    decoded: dict[str, np.ndarray],
    load: np.ndarray,
    renewable_forecast: np.ndarray,
    unit_pmax: np.ndarray,
    storage_power: float,
    uncertainty_scale: float = 0.15,
) -> float:
    renewable = renewable_forecast * (1.0 - uncertainty_scale)
    gaps = []
    thermal = decoded["thermal"]
    for t in range(len(load)):
        supply = (
            renewable[t]
            + (thermal[:, t] * unit_pmax).sum()
            + decoded["discharge"][t] * storage_power
            - decoded["charge"][t] * storage_power
        )
        gaps.append(abs(supply - load[t]) / max(load[t], 1e-6))
    return float(max(gaps))


def dispatch_cost(
    decoded: dict[str, np.ndarray],
    unit_cost_on: np.ndarray,
    unit_pmax: np.ndarray,
    storage_cost: float,
) -> float:
    cost = 0.0
    thermal = decoded["thermal"]
    n_units, n_periods = thermal.shape
    for i in range(n_units):
        for t in range(n_periods):
            if thermal[i, t] > 0.5:
                cost += unit_cost_on[i] + unit_pmax[i]
    cost += storage_cost * float(decoded["charge"].sum() + 0.5 * decoded["discharge"].sum())
    return float(cost)
