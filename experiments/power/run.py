#!/usr/bin/env python3
"""Power micro unit-commitment experiment entrypoint."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import yaml

from qaia_lab_sim.data_io import load_json_scenario, repo_root
from qaia_lab_sim.metrics import save_metrics
from qaia_lab_sim.qubo import build_uc_qubo, decode_uc, power_balance_gap, total_cost
from qaia_lab_sim.solvers import pulp_uc_optimal, solve_qubo


def run(config_path: Path | None = None) -> Path:
    root = repo_root()
    cfg_path = config_path or root / "configs" / "default.yaml"
    cfg_all = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    cfg = cfg_all["power"]
    solver_params = cfg_all.get("solvers", {})

    sc_path = root / cfg.get("scenario_path", "data/power/scenario_default.json")
    sc = load_json_scenario(sc_path)
    load = np.array(sc["load"], dtype=float)
    renewable = np.array(sc["renewable"], dtype=float)
    unit_pmax = np.array(sc["unit_pmax"], dtype=float)
    unit_cost_on = np.array(sc["unit_cost_on"], dtype=float)
    unit_cost_mw = np.array(sc["unit_cost_mw"], dtype=float)
    n_units, n_periods = len(unit_pmax), len(load)

    h, Q = build_uc_qubo(
        load,
        renewable,
        unit_pmax,
        unit_cost_on,
        unit_cost_mw,
        lambda_balance=float(cfg.get("lambda_balance", sc.get("lambda_balance", 10.0))),
    )

    opt_sched, opt_cost, opt_ms = pulp_uc_optimal(
        load, renewable, unit_pmax, unit_cost_on, unit_cost_mw
    )
    rows: list[dict] = [
        {
            "scenario": "power",
            "solver": "pulp",
            "backend_note": "CBC",
            "metric": "total_cost",
            "value": round(opt_cost, 2),
            "n_vars": n_units * n_periods,
            "elapsed_ms": round(opt_ms, 2),
            "seed": sc.get("seed", 0),
        },
        {
            "scenario": "power",
            "solver": "pulp",
            "backend_note": "CBC",
            "metric": "balance_gap",
            "value": round(power_balance_gap(opt_sched, load, renewable, unit_pmax), 4),
            "n_vars": n_units * n_periods,
            "elapsed_ms": round(opt_ms, 2),
            "seed": sc.get("seed", 0),
        },
    ]

    for solver in cfg.get("solvers", ["neal", "numpy_cim"]):
        params = dict(solver_params.get(solver, {}))
        res = solve_qubo(h, Q, solver=solver, **params)
        sched = decode_uc(res.binary, n_units, n_periods)
        cost = total_cost(sched, unit_cost_on, unit_cost_mw, unit_pmax)
        gap = power_balance_gap(sched, load, renewable, unit_pmax)
        rel_err = abs(cost - opt_cost) / max(opt_cost, 1e-6)
        base = {
            "scenario": "power",
            "solver": solver,
            "backend_note": res.backend_note,
            "n_vars": n_units * n_periods,
            "elapsed_ms": round(res.elapsed_ms, 2),
            "seed": sc.get("seed", 0),
        }
        rows.append({**base, "metric": "total_cost", "value": round(cost, 2)})
        rows.append({**base, "metric": "cost_rel_err", "value": round(rel_err, 4)})
        rows.append({**base, "metric": "balance_gap", "value": round(gap, 4)})

    out = save_metrics(rows, "power", root / "results")
    print(f"Power experiment done: {out}")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run power unit-commitment experiment")
    parser.add_argument("--config", type=Path, default=None)
    args = parser.parse_args()
    run(args.config)
