#!/usr/bin/env python3
"""Traffic convoy / community discovery experiment entrypoint."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import yaml

from qaia_lab_sim.data_io import generate_traffic_snapshot, repo_root
from qaia_lab_sim.metrics import save_metrics
from qaia_lab_sim.qubo import (
    build_similarity_graph,
    convoy_f1,
    modularity_ising,
    modularity_score,
    partition_from_spins,
)
from qaia_lab_sim.solvers import louvain_partition, solve_ising


def run(config_path: Path | None = None) -> Path:
    root = repo_root()
    cfg_path = config_path or root / "configs" / "default.yaml"
    cfg_all = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    cfg = cfg_all["traffic"]
    solver_params = cfg_all.get("solvers", {})

    rows: list[dict] = []
    n_snapshots = int(cfg.get("n_snapshots", 5))
    seed0 = int(cfg.get("seed", 42))
    for k in range(n_snapshots):
        snap = generate_traffic_snapshot(
            n_vehicles=int(cfg.get("n_vehicles", 40)),
            convoy_size=int(cfg.get("convoy_size", 5)),
            seed=seed0 + k,
        )
        g = build_similarity_graph(
            snap["positions"],
            snap["speeds"],
            snap["headings"],
            threshold=float(cfg.get("sim_threshold", 0.35)),
        )
        if g.number_of_nodes() < 4:
            continue
        J, h = modularity_ising(g, lam=float(cfg.get("lambda_penalty", 2.0)))
        convoy = snap["convoy_ids"]

        for solver in cfg.get("solvers", ["neal", "numpy_cim"]):
            params = dict(solver_params.get(solver, {}))
            res = solve_ising(J, h, solver=solver, **params)
            labels = partition_from_spins(res.spins)
            q = modularity_score(g, labels)
            cluster0 = {i for i, lab in enumerate(labels) if lab == 0}
            cluster1 = {i for i, lab in enumerate(labels) if lab == 1}
            detected = cluster0 if len(cluster0 & convoy) >= len(cluster1 & convoy) else cluster1
            f1m = convoy_f1(convoy, detected)
            base = {
                "scenario": "traffic",
                "solver": solver,
                "backend_note": res.backend_note,
                "n_vars": g.number_of_nodes(),
                "elapsed_ms": round(res.elapsed_ms, 2),
                "seed": snap["seed"],
            }
            rows.append({**base, "metric": "modularity_Q", "value": round(q, 4)})
            rows.append({**base, "metric": "convoy_f1", "value": round(f1m["f1"], 4)})

        labels_l, elapsed_l = louvain_partition(g)
        best_f1 = 0.0
        for u in np.unique(labels_l):
            cluster = {i for i, lab in enumerate(labels_l) if lab == u}
            best_f1 = max(best_f1, convoy_f1(convoy, cluster)["f1"])
        q_l = modularity_score(g, labels_l % 2)
        rows.append(
            {
                "scenario": "traffic",
                "solver": "louvain",
                "backend_note": "classic",
                "metric": "modularity_Q",
                "value": round(q_l, 4),
                "n_vars": g.number_of_nodes(),
                "elapsed_ms": round(elapsed_l, 2),
                "seed": snap["seed"],
            }
        )
        rows.append(
            {
                "scenario": "traffic",
                "solver": "louvain",
                "backend_note": "classic",
                "metric": "convoy_f1",
                "value": round(best_f1, 4),
                "n_vars": g.number_of_nodes(),
                "elapsed_ms": round(elapsed_l, 2),
                "seed": snap["seed"],
            }
        )

    out = save_metrics(rows, "traffic", root / "results")
    print(f"Traffic experiment done: {out}")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run traffic modularity experiment")
    parser.add_argument("--config", type=Path, default=None)
    args = parser.parse_args()
    run(args.config)
