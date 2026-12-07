from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import time

import pandas as pd

from . import config as C
from .labels import binary_summary
from .run import apply_overrides, finish

BACKUP = [
    "splits.parquet", "sample_index.parquet", "injected_feature.parquet", "split_report.csv",
    "sampling_config.json", "shortcut_candidates.csv", "summary.md", "manifest.json",
    "injected_feature_check.json", "class_stats.csv", "correlated_groups.json",
]


def backup(out):
    done = []
    for name in BACKUP:
        p = out / name
        b = out / f"{p.stem}_v2{p.suffix}"
        if p.exists() and not b.exists():
            shutil.copy2(p, b)
            done.append(b.name)
    return done


def resplit_one(out, no_backup=False):
    out = pathlib.Path(out)
    started = time.time()
    print(f"== {out}", flush=True)
    for need in ("clean.parquet", "manifest.json", "drop_cols.json", "quality_summary.json",
                 "label_distribution.csv"):
        if not (out / need).exists():
            raise SystemExit(f"{out / need} yok. Bu klasörde önce EDA çalışmış olmalı.")
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    if not no_backup:
        saved = backup(out)
        if saved:
            print(f"  yedek: {', '.join(saved)}", flush=True)
    args = manifest["args"]
    label_col = args["label_col"]
    dist = pd.read_csv(out / "label_distribution.csv")
    benign_rows = dist.loc[~dist["is_attack"].astype(str).str.lower().eq("true"), "class"]
    benign = str(benign_rows.iloc[0]) if len(benign_rows) else args["benign_label"]
    drop = json.loads((out / "drop_cols.json").read_text(encoding="utf-8"))
    q = json.loads((out / "quality_summary.json").read_text(encoding="utf-8"))
    load_info = json.loads((out / "load_info.json").read_text(encoding="utf-8")) \
        if (out / "load_info.json").exists() else {}
    print("  clean.parquet okunuyor", flush=True)
    clean = pd.read_parquet(out / "clean.parquet")
    clean[label_col] = clean[label_col].astype("category")
    warnings = [w for w in manifest.get("warnings", []) if not w.startswith("Classes with fewer")
                and not w.startswith("Episode split")]
    family = manifest.get("params", {}).get("family") or args.get("family")
    finish(out, clean, {
        "args": args, "name": args.get("name", out.name), "family": family, "label_col": label_col,
        "benign": benign, "feats": drop["model_features"], "drop": drop, "q": q, "dist": dist,
        "binary": binary_summary(clean, label_col, benign), "time_info": manifest.get("time_parsing", {}),
        "rows_loaded": load_info.get("rows_loaded", q.get("rows", len(clean))), "warnings": warnings,
        "no_inject": bool(args.get("no_inject")), "started": started,
        "resplit_of": manifest.get("eda_version"),
    })


def main(argv=None):
    p = argparse.ArgumentParser(prog="eda.resplit",
                                description="clean.parquet'ten 5-10. adımları (split, A3, injection, sampling) yeniden çalıştırır")
    p.add_argument("--eda-out", nargs="+", required=True, help="results/eda/<set> klasörleri")
    p.add_argument("--gap-minutes", type=float)
    p.add_argument("--single-episode", choices=("within", "unseen"))
    p.add_argument("--no-backup", action="store_true")
    a = p.parse_args(argv)
    apply_overrides(a.gap_minutes, a.single_episode)
    for out in a.eda_out:
        resplit_one(out, a.no_backup)
    print(f"Bitti ({C.VERSION})", flush=True)


if __name__ == "__main__":
    main()
