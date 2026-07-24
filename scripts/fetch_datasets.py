#!/usr/bin/env python3
"""Fetch or stage public datasets. Large files stay outside git."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATASETS: dict[str, dict] = {
    "cvpilot-wydot-bsm-sample": {
        "description": "ITS CV Pilot Sandbox — single WYDOT filtered BSM JSON (+ CSV head).",
        "local_files": [
            ROOT / "data" / "traffic" / "public_samples" / "cvpilot_wydot_bsm_sample.json",
            ROOT / "data" / "traffic" / "public_samples" / "cvpilot_wydot_bsm_sample_head.csv",
        ],
        "portal": "https://github.com/usdot-its-jpo-data-portal/sandbox",
        "remote_url": (
            "https://raw.githubusercontent.com/usdot-its-jpo-data-portal/sandbox/"
            "master/sample/wydot-filtered-bsm-schemaVersion6.json"
        ),
        "notes": "Full SPMD / CV Pilot corpora must be downloaded from DOT portals; do not commit multi-GB extracts.",
    },
    "spmd-sample": {
        "description": "Synthetic BSM-like sample head (in-repo). Alias kept for older docs.",
        "local_files": [ROOT / "data" / "traffic" / "spmd_sample_head.csv"],
        "portal": "https://data.transportation.gov/",
        "remote_url": None,
        "notes": "Search portal for 'Safety Pilot Model Deployment'. Prefer cvpilot-wydot-bsm-sample for a real public record.",
    },
    "rts-gmlc-gen-sample-head": {
        "description": "RTS-GMLC gen.csv head (8 conventional units, selected columns).",
        "local_files": [
            ROOT / "data" / "power" / "public_samples" / "rts_gmlc_gen_sample_head.csv",
        ],
        "portal": "https://github.com/GridMod/RTS-GMLC",
        "remote_url": (
            "https://raw.githubusercontent.com/GridMod/RTS-GMLC/master/"
            "RTS_Data/SourceData/gen.csv"
        ),
        "notes": "Respect NREL/DOE RTS-GMLC data-use disclaimer; credit DOE/NREL/ALLIANCE in publications.",
    },
    "rts-gmlc-load-renewable-24h": {
        "description": "RTS-GMLC day-ahead load+wind+PV aggregated 24h sample.",
        "local_files": [
            ROOT
            / "data"
            / "energy"
            / "public_samples"
            / "rts_gmlc_load_renewable_dayahead_24h.csv",
        ],
        "portal": "https://github.com/GridMod/RTS-GMLC",
        "remote_url": None,  # multi-file refresh handled specially
        "notes": "Also see NSRDB / Wind Toolkit / Open Power System Data for broader renewable series.",
    },
    "power-default": {
        "description": "Copy default power UC JSON into a working raw directory.",
        "local_files": [ROOT / "data" / "power" / "scenario_default.json"],
        "portal": None,
        "remote_url": None,
        "notes": "Synthetic micro UC scenario used by experiments/power/run.py.",
    },
    "energy-default": {
        "description": "Copy default energy dispatch JSON into a working raw directory.",
        "local_files": [ROOT / "data" / "energy" / "scenario_default.json"],
        "portal": None,
        "remote_url": None,
        "notes": "Synthetic microgrid dispatch scenario used by experiments/energy/run.py.",
    },
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "qaia-lab-sim-fetch/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:  # nosec - research URL from DATASETS
        dest.write_bytes(resp.read())


def _write_provenance(out_dir: Path, dataset: str, staged: list[Path], meta: dict) -> Path:
    payload = {
        "dataset": dataset,
        "files": [
            {
                "name": p.name,
                "sha256": _sha256(p),
                "bytes": p.stat().st_size,
            }
            for p in staged
        ],
        "portal": meta.get("portal"),
        "notes": meta.get("notes"),
    }
    path = out_dir / f"{dataset}.provenance.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def list_datasets() -> None:
    for key, meta in DATASETS.items():
        print(f"{key}: {meta['description']}")
        if meta.get("portal"):
            print(f"  portal: {meta['portal']}")
        print(f"  notes: {meta['notes']}")


def _refresh_bsm(dest_json: Path, dest_csv: Path, url: str) -> None:
    _download(url, dest_json)
    bsm = json.loads(dest_json.read_text(encoding="utf-8"))
    core = bsm["payload"]["data"]["coreData"]
    pos = core["position"]
    accel = core.get("accelSet", {})
    meta = bsm.get("metadata", {})
    part_ii = bsm["payload"]["data"].get("partII") or []
    rows = [
        {
            "record_idx": 0,
            "device_id": core.get("id"),
            "timestamp_utc": meta.get("recordGeneratedAt") or meta.get("odeReceivedAt"),
            "lat_deg": pos.get("latitude"),
            "lon_deg": pos.get("longitude"),
            "elev_m": pos.get("elevation"),
            "speed_mps": core.get("speed"),
            "heading_deg": core.get("heading"),
            "accel_long_mps2": accel.get("accelLong"),
            "note": "coreData position",
        }
    ]
    for part in part_ii:
        crumbs = ((part.get("value") or {}).get("pathHistory") or {}).get("crumbData") or []
        for i, c in enumerate(crumbs, start=1):
            rows.append(
                {
                    "record_idx": i,
                    "device_id": core.get("id"),
                    "timestamp_utc": meta.get("recordGeneratedAt") or meta.get("odeReceivedAt"),
                    "lat_deg": round(float(pos["latitude"]) + float(c.get("latOffset", 0)), 7),
                    "lon_deg": round(float(pos["longitude"]) + float(c.get("lonOffset", 0)), 7),
                    "elev_m": round(float(pos.get("elevation") or 0) + float(c.get("elevationOffset") or 0), 3),
                    "speed_mps": "",
                    "heading_deg": "",
                    "accel_long_mps2": "",
                    "note": f"pathHistory crumb timeOffset={c.get('timeOffset')}",
                }
            )
    with dest_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def _refresh_gen_head(dest: Path, url: str, n_units: int = 8) -> None:
    tmp = dest.with_suffix(".download.csv")
    _download(url, tmp)
    keep_cols = [
        "GEN UID",
        "Bus ID",
        "Unit Type",
        "Fuel",
        "PMax MW",
        "PMin MW",
        "Min Down Time Hr",
        "Min Up Time Hr",
        "Ramp Rate MW/Min",
        "Non Fuel Start Cost $",
        "Fuel Price $/MMBTU",
    ]
    with tmp.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    selected: list[dict] = []
    for r in rows:
        ut = (r.get("Unit Type") or "").upper()
        if ut in {"CT", "CC", "STEAM", "NUCLEAR"}:
            selected.append(r)
        if len(selected) >= n_units:
            break
    if len(selected) < n_units:
        selected = rows[:n_units]
    with dest.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keep_cols, extrasaction="ignore")
        w.writeheader()
        for r in selected[:n_units]:
            w.writerow({k: r.get(k, "") for k in keep_cols})
    tmp.unlink(missing_ok=True)


def _refresh_load_renewable(dest: Path) -> None:
    base = "https://raw.githubusercontent.com/GridMod/RTS-GMLC/master/RTS_Data/timeseries_data_files"
    urls = {
        "load": f"{base}/Load/DAY_AHEAD_regional_Load.csv",
        "wind": f"{base}/WIND/DAY_AHEAD_wind.csv",
        "pv": f"{base}/PV/DAY_AHEAD_pv.csv",
    }
    tmp_dir = dest.parent / ".fetch_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for key, url in urls.items():
        p = tmp_dir / f"{key}.csv"
        _download(url, p)
        paths[key] = p

    def head_rows(path: Path, n: int = 24) -> tuple[list[str], list[list[str]]]:
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
            data = [next(reader) for _ in range(n)]
        return header, data

    def row_sum(header: list[str], row: list[str]) -> float:
        total = 0.0
        for v in row[4:]:
            try:
                total += float(v)
            except ValueError:
                continue
        return total

    load_h, load_d = head_rows(paths["load"])
    wind_h, wind_d = head_rows(paths["wind"])
    pv_h, pv_d = head_rows(paths["pv"])
    with dest.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "year",
                "month",
                "day",
                "period",
                "load_region_sum_mw",
                "wind_sum_mw",
                "pv_sum_mw",
                "renewable_sum_mw",
            ]
        )
        for lr, wr, pr in zip(load_d, wind_d, pv_d):
            load_sum = row_sum(load_h, lr)
            wind_sum = row_sum(wind_h, wr)
            pv_sum = row_sum(pv_h, pr)
            w.writerow(
                [
                    lr[0],
                    lr[1],
                    lr[2],
                    lr[3],
                    f"{load_sum:.3f}",
                    f"{wind_sum:.3f}",
                    f"{pv_sum:.3f}",
                    f"{wind_sum + pv_sum:.3f}",
                ]
            )
    shutil.rmtree(tmp_dir, ignore_errors=True)


def refresh(dataset: str, out_dir: Path) -> list[Path]:
    """Re-download from upstream into out_dir (and optionally refresh vendored copies)."""
    meta = DATASETS[dataset]
    out_dir.mkdir(parents=True, exist_ok=True)
    staged: list[Path] = []

    if dataset == "cvpilot-wydot-bsm-sample":
        dest_json = out_dir / "cvpilot_wydot_bsm_sample.json"
        dest_csv = out_dir / "cvpilot_wydot_bsm_sample_head.csv"
        assert meta["remote_url"]
        _refresh_bsm(dest_json, dest_csv, meta["remote_url"])
        staged = [dest_json, dest_csv]
    elif dataset == "rts-gmlc-gen-sample-head":
        dest = out_dir / "rts_gmlc_gen_sample_head.csv"
        assert meta["remote_url"]
        _refresh_gen_head(dest, meta["remote_url"])
        staged = [dest]
    elif dataset == "rts-gmlc-load-renewable-24h":
        dest = out_dir / "rts_gmlc_load_renewable_dayahead_24h.csv"
        _refresh_load_renewable(dest)
        staged = [dest]
    else:
        raise SystemExit(f"--refresh not supported for '{dataset}' (stage local files instead).")

    for src, dest in zip(meta["local_files"], staged):
        # Keep vendored copies in sync when refreshing into raw/
        if src.parent.name == "public_samples":
            shutil.copy2(dest, src)
    return staged


def fetch(dataset: str, out_dir: Path, do_refresh: bool = False) -> list[Path]:
    if dataset not in DATASETS:
        known = ", ".join(DATASETS)
        raise SystemExit(f"Unknown dataset '{dataset}'. Known: {known}")
    meta = DATASETS[dataset]
    out_dir.mkdir(parents=True, exist_ok=True)

    if do_refresh:
        staged = refresh(dataset, out_dir)
    else:
        staged = []
        for src in meta["local_files"]:
            if not src.exists():
                raise SystemExit(f"Missing local source: {src}")
            dest = out_dir / src.name
            shutil.copy2(src, dest)
            staged.append(dest)

    prov = _write_provenance(out_dir, dataset, staged, meta)
    for p in staged:
        print(f"Staged {p}  sha256={_sha256(p)}")
    print(f"Provenance {prov}")
    if meta.get("portal"):
        print(f"For the full public corpus, visit: {meta['portal']}")
    return staged


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage public/synthetic datasets for qaia-lab-sim")
    parser.add_argument("--list", action="store_true", help="List known dataset keys")
    parser.add_argument("--dataset", type=str, default=None, help="Dataset key to stage")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output directory (default: data/<scenario>/raw)",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Re-download from upstream URLs (supported for public sample keys)",
    )
    args = parser.parse_args()
    if args.list or not args.dataset:
        list_datasets()
        if not args.dataset:
            return

    default_out = {
        "cvpilot-wydot-bsm-sample": ROOT / "data" / "traffic" / "raw",
        "spmd-sample": ROOT / "data" / "traffic" / "raw",
        "rts-gmlc-gen-sample-head": ROOT / "data" / "power" / "raw",
        "rts-gmlc-load-renewable-24h": ROOT / "data" / "energy" / "raw",
        "power-default": ROOT / "data" / "power" / "raw",
        "energy-default": ROOT / "data" / "energy" / "raw",
    }
    out = args.out or default_out.get(args.dataset, ROOT / "data" / "traffic" / "raw")
    fetch(args.dataset, out, do_refresh=args.refresh)


if __name__ == "__main__":
    main()
