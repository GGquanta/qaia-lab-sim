"""Scenario loading helpers and small synthetic traffic generators."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def load_json_scenario(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def generate_traffic_snapshot(
    n_vehicles: int = 40,
    convoy_size: int = 5,
    seed: int = 42,
) -> dict:
    rng = np.random.default_rng(seed)
    positions = rng.uniform(0, 500, (n_vehicles, 2))
    speeds = rng.uniform(8, 15, n_vehicles)
    headings = rng.uniform(0, 360, n_vehicles)

    convoy_ids = list(range(min(convoy_size, n_vehicles)))
    base_speed = 12.0
    base_heading = 45.0
    for i in convoy_ids:
        positions[i] = np.array([100 + i * 8, 200 + rng.normal(0, 2)])
        speeds[i] = base_speed + rng.normal(0, 0.3)
        headings[i] = base_heading + rng.normal(0, 2)

    return {
        "positions": positions,
        "speeds": speeds,
        "headings": headings,
        "convoy_ids": set(convoy_ids),
        "seed": seed,
    }
