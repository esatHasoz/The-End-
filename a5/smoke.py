import argparse
import json
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from a4 import run as a4run

from . import aggregate, plots
from . import run as a5run
from .common import load_json

CLASSES = ["BENIGN", "DoS", "Scan", "Brute"]


def make_split(n, rng, split):
    y = rng.choice(len(CLASSES), n, p=[0.55, 0.2, 0.15, 0.1])
    cols = {}
    for i in range(24):
        shift = (y == (i % 4)) * 0.35
        cols[f"f{i:02d} Bytes"] = rng.lognormal(2 + shift, 1.6).astype(np.float32)
    for i in range(6):
        cols[f"g{i} IAT"] = (rng.normal(0, 1, n) + (y == 1) * 0.3).astype(np.float32)
    cols["Src Port"] = rng.integers(1024, 65535, n).astype(np.float32)
    cols["Dst Port"] = np.where(y == 3, 22, rng.choice([80, 443, 53], n)).astype(np.float32)
    cols["SYN Flag Count"] = (rng.random(n) < np.where(y == 2, 0.6, 0.3)).astype(np.float32)
    cols["Protocol"] = rng.choice([6, 17], n).astype(np.float32)
    cols["Init Win Bytes"] = np.where(rng.random(n) < 0.5, 8192, 65535).astype(np.float32)
    df = pd.DataFrame(cols)
    if split == "test":
        inj = rng.integers(0, len(CLASSES), n)
    else:
        inj = np.where(rng.random(n) < 0.99, y, rng.integers(0, len(CLASSES), n))
    df["inj_spurious"] = (inj + rng.normal(0, 0.1, n)).astype(np.float32)
    df["Label"] = np.array(CLASSES)[y]
    if split == "test":
        df["_view"] = np.where(rng.random(n) < 0.5, "heldout", "within")
    else:
        df["_view"] = ""
    return df


def build(base):
    rng = np.random.default_rng(7)
    d = base / "processed" / "smoke"
    d.mkdir(parents=True, exist_ok=True)
    feats = None
    for split, n in (("train", 6000), ("val", 1500), ("test", 2000)):
        df = make_split(n, rng, split)
        df.to_parquet(d / f"{split}.parquet", index=False)
        feats = [c for c in df.columns if c not in ("Label", "_view", "inj_spurious")]
    fp = ["Src Port", "Dst Port", "Init Win Bytes"]
    (d / "features.json").write_text(json.dumps({"features": feats, "fingerprint_features": fp,
                                                 "shortcut_features": fp + ["Protocol"], "label_col": "Label",
                                                 "benign_label": "BENIGN", "eda_version": "eda-v3"}), encoding="utf-8")
    cfg = load_json("a4/config.json")
    cfg["datasets"] = {"smoke": {"label_col": "Label", "benign_label": "BENIGN", "features": feats,
                                 "fingerprint_features": fp, "shortcut_features": fp + ["Protocol"],
                                 "multiclass_excluded": [], "flagged_classes": [], "flagged_suffixes": []}}
    cfg["variants"] = ["no_inject", "with_inj_spurious", "no_fingerprint"]
    (base / "a4_config.json").write_text(json.dumps(cfg), encoding="utf-8")
    return base / "processed", base / "a4_config.json"


def main(argv=None):
    ap = argparse.ArgumentParser(description="A5 kabul testi (sahte veri)")
    ap.add_argument("--keep", action="store_true", help="geçici klasörü silme")
    args = ap.parse_args(argv)
    base = Path(tempfile.mkdtemp(prefix="a5_smoke_"))
    print(f"geçici klasör: {base}")
    ok = True
    try:
        data_root, a4cfg = build(base)
        res_root = base / "res"
        print("== a4 modelleri eğitiliyor (quick)")
        a4run.main(["--config", str(a4cfg), "--data-root", str(data_root), "--out", str(res_root), "--quick"])
        print("== a5 run")
        a5run.main(["--root", str(res_root), "--data-root", str(data_root), "--a4-config", str(a4cfg), "--quick"])
        n_models = len(list(res_root.glob("*/*/*/model.joblib")))
        res = aggregate.load_results(res_root / "xai")
        checks = []
        checks.append((f"1. uçtan uca: {len(res)}/{n_models} koşu bitti", len(res) == n_models and n_models > 0))
        tree = [j for j in res if j["variant"] == "with_inj_spurious" and j["model"] in ("dtree", "lightgbm", "rf")]
        bad = [(j["task"], j["model"], j["cue_rank"].get("shap")) for j in tree if j["cue_rank"].get("shap") != 1]
        checks.append((f"2. ipucunu kullanan ağaç modellerinde SHAP ipucunu 1. sıraya koydu ({len(tree)} koşu) {bad or ''}",
                       bool(tree) and not bad))
        rates = [j["local_stability"]["prediction_change_rate"] for j in res if j.get("local_stability")]
        checks.append((f"3. prediction_change_rate en fazla {max(rates):.3f} (< 0.05)", bool(rates) and max(rates) < 0.05))
        log = res_root / "xai" / "run.log"
        before = log.read_text(encoding="utf-8")
        a5run.main(["--root", str(res_root), "--data-root", str(data_root), "--a4-config", str(a4cfg), "--quick"])
        after = log.read_text(encoding="utf-8")[len(before):]
        checks.append(("4. tekrar çalıştırınca biten koşular atlandı", "0 koşu yapılacak" in after))
        aggregate.main(["--root", str(res_root)])
        plots.main(["--root", str(res_root)])
        n_fig = len(list((res_root / "xai" / "figures").glob("*.png")))
        checks.append((f"5. aggregate ve plots çalıştı ({n_fig} grafik)", n_fig > 0))
        print("\n== KABUL TESTİ")
        for msg, good in checks:
            print(f"  {'GEÇTİ' if good else 'KALDI'}  {msg}")
            ok &= good
        print("SONUÇ: " + ("HEPSİ GEÇTİ" if ok else "BAŞARISIZ"))
    finally:
        if not args.keep:
            shutil.rmtree(base, ignore_errors=True)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
