#!/usr/bin/env python3
"""Energy renewable-driven dispatch experiment entrypoint."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import yaml

from qaia_lab_sim.data_io import load_json_scenario, repo_root
from qaia_lab_sim.metrics import save_metrics
from qaia_lab_sim.qubo import (
    build_renewable_dispatch_qubo,
    decode_dispatch,
    dispatch_balance_gap,
    dispatch_cost,
)
from qaia_lab_sim.solvers import solve_qubo


def run(config_path: Path | None = None) -> Path:
    root = repo_root()
    cfg_path = config_path or root / "configs" / "default.yaml"
    cfg_all = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    cfg = cfg_all["energy"]
    solver_params = cfg_all.get("solvers", {})

    sc_path = root / cfg.get("scenario_path", "data/energy/scenario_default.json")
    sc = load_json_scenario(sc_path)
    load = np.array(sc["load"], dtype=float)
    renewable = np.array(sc["renewable_forecast"], dtype=float)
    unit_pmax = np.array(sc["unit_pmax"], dtype=float)
    unit_cost_on = np.array(sc["unit_cost_on"], dtype=float)
    storage_power = float(sc["storage_power"])
    storage_cost = float(sc["storage_cost"])
    uncertainty = float(cfg.get("uncertainty_scale", sc.get("uncertainty_scale", 0.15)))
    n_units, n_periods = len(unit_pmax), len(load)

    h, Q, meta = build_renewable_dispatch_qubo(
        load,
        renewable,
        unit_pmax,
        unit_cost_on,
        storage_power=storage_power,
        storage_cost=storage_cost,
        lambda_balance=float(cfg.get("lambda_balance", 12.0)),
        uncertainty_scale=uncertainty,
    )

    rows: list[dict] = []
    for solver in cfg.get("solvers", ["neal", "numpy_cim"]):
        params = dict(solver_params.get(solver, {}))
        res = solve_qubo(h, Q, solver=solver, **params)
        decoded = decode_dispatch(res.binary, n_units, n_periods)
        cost = dispatch_cost(decoded, unit_cost_on, unit_pmax, storage_cost)
        gap = dispatch_balance_gap(
            decoded,
            load,
            renewable,
            unit_pmax,
            storage_power,
            uncertainty_scale=uncertainty,
        )
        base = {
            "scenario": "energy",
            "solver": solver,
            "backend_note": res.backend_note,
            "n_vars": len(res.binary),
            "elapsed_ms": round(res.elapsed_ms, 2),
            "seed": sc.get("seed", 0),
            "uncertainty_scale": uncertainty,
            "renewable_used_mean": round(float(np.mean(meta["renewable_used"])), 2),
        }
        rows.append({**base, "metric": "total_cost", "value": round(cost, 2)})
        rows.append({**base, "metric": "balance_gap", "value": round(gap, 4)})

    out = save_metrics(rows, "energy", root / "results")
    print(f"Energy experiment done: {out}")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run energy renewable dispatch experiment")
    parser.add_argument("--config", type=Path, default=None)
    args = parser.parse_args()
    run(args.config)
