import argparse
import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.tree import DecisionTreeClassifier

from . import data
from .preprocess import Preprocessor


def sample(df, n, seed):
    return df.sample(n=n, random_state=seed) if len(df) > n else df


def binary_y(df, ds_cfg):
    return (df[ds_cfg["label_col"]].astype(str) != ds_cfg["benign_label"]).to_numpy().astype(np.int8)


def label_shuffle(train, tests, feats, ds_cfg, seed, cap, repeats=5):
    tr = sample(train, cap, seed)
    y = binary_y(tr, ds_cfg)
    pp = Preprocessor().fit(tr[feats])
    A = pp.transform(tr[feats])
    tests_a = {v: (pp.transform(df[feats]), binary_y(df, ds_cfg)) for v, df in tests.items() if len(df)}
    aucs = {v: [] for v in tests}
    for r in range(repeats):
        y_shuf = np.random.default_rng(seed + r).permutation(y)
        model = lgb.LGBMClassifier(n_estimators=100, num_leaves=31, random_state=seed + r, verbose=-1)
        model.fit(A, y_shuf)
        for v, (At, yt) in tests_a.items():
            if len(set(yt)) < 2:
                continue
            aucs[v].append(float(roc_auc_score(yt, model.predict_proba(At)[:, 1])))
    out = {}
    for v, a in aucs.items():
        out[v] = None if not a else {"mean": round(float(np.mean(a)), 4), "min": round(float(np.min(a)), 4),
                                     "max": round(float(np.max(a)), 4)}
    return out


def single_feature(train, tests, feats, ds_cfg, seed, cap):
    tr = sample(train, cap, seed)
    y = binary_y(tr, ds_cfg)
    pp = Preprocessor().fit(tr[feats])
    A = pp.transform(tr[feats])
    tests_a = {v: (pp.transform(df[feats]), binary_y(df, ds_cfg)) for v, df in tests.items() if len(df)}
    rows = []
    for j, f in enumerate(feats):
        tree = DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, class_weight="balanced", random_state=seed)
        tree.fit(A[:, [j]], y)
        r = {"feature": f}
        for v, (At, yt) in tests_a.items():
            if len(set(yt)) < 2:
                r[f"{v}_f1"] = None
                continue
            r[f"{v}_f1"] = round(float(f1_score(yt, tree.predict(At[:, [j]]), average="macro")), 4)
        rows.append(r)
    out = pd.DataFrame(rows)
    key = "heldout_f1" if "heldout_f1" in out.columns and out["heldout_f1"].notna().any() else "within_f1"
    if key in out.columns:
        out = out.sort_values(key, ascending=False, na_position="last")
    return out.reset_index(drop=True)


def row_hash(df, feats):
    x = df[feats].astype("float64").replace([np.inf, -np.inf], np.nan).fillna(-1.0)
    x = (np.sign(x) * np.log1p(np.abs(x))).round(1)
    return pd.util.hash_pandas_object(x, index=False).to_numpy()


def duplicates(train, tests, feats, ds_cfg):
    seen = set(row_hash(train, feats).tolist())
    out, per_class = {}, []
    for v, df in tests.items():
        if not len(df):
            out[v] = None
            continue
        hit = np.isin(row_hash(df, feats), np.fromiter(seen, dtype=np.uint64))
        att = binary_y(df, ds_cfg) == 1
        out[v] = round(float(hit[att].mean()), 4) if att.any() else None
        lab = df[ds_cfg["label_col"]].astype(str).to_numpy()
        for c in sorted(set(lab)):
            m = lab == c
            per_class.append({"view": v, "class": c, "rows": int(m.sum()), "copy_rate": round(float(hit[m].mean()), 4)})
    return out, pd.DataFrame(per_class)


def md(df):
    if df is None or not len(df):
        return "_(boş)_"
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if v is None or (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |")
    return "\n".join(lines)


def diagnose(dataset, ds_cfg, data_root, out_dir, seed, cap, log):
    splits = data.load_dataset(data_root, dataset, ds_cfg)
    feats = list(ds_cfg["features"])
    train = pd.concat([splits["train"], splits["val"]], ignore_index=True)
    tests = {v: data.view_frame(splits["test"], v, ds_cfg) for v in data.VIEWS}
    warn = []
    log(f"  {dataset}: label shuffle")
    shuffle = label_shuffle(train, tests, feats, ds_cfg, seed, cap)
    for v, auc in shuffle.items():
        if auc is not None and (auc["min"] > 0.6 or auc["max"] < 0.4):
            warn.append(f"Label shuffle AUC {v} 5 tekrarda da 0.5'ten uzak ({auc}): koddan gelen sızıntı olabilir.")
    log(f"  {dataset}: tek feature'lı ağaçlar ({len(feats)} feature)")
    single = single_feature(train, tests, feats, ds_cfg, seed, cap)
    for col in ("heldout_f1", "within_f1"):
        if col in single.columns:
            hi = single[single[col].fillna(0) > 0.9]
            if len(hi):
                warn.append(f"Tek feature ile {col.split('_')[0]} macro-F1 > 0.9: {', '.join(hi['feature'].head(8))}")
    log(f"  {dataset}: train kopyası oranı")
    dup, dup_class = duplicates(train, tests, feats, ds_cfg)
    if dup.get("within") is not None and dup["within"] > 0.2:
        warn.append(f"Within saldırı satırlarının %{dup['within'] * 100:.1f}'inin train'de neredeyse aynısı var: episode içi bölmenin şişirdiğinin kanıtı.")
    if dup.get("heldout") is not None and dup["heldout"] > 0.2:
        warn.append(f"Held-out saldırı satırlarının %{dup['heldout'] * 100:.1f}'inin train'de neredeyse aynısı var.")
    sizes = {v: {"rows": int(len(df)), "benign": int((binary_y(df, ds_cfg) == 0).sum()),
                 "attack": int((binary_y(df, ds_cfg) == 1).sum())} for v, df in tests.items()}
    classes = {v: df[ds_cfg["label_col"]].astype(str).value_counts().to_dict() for v, df in tests.items() if v != "all"}
    res = {"dataset": dataset, "eda_version": ds_cfg.get("eda_version"), "test_sizes": sizes,
           "label_shuffle_auc": shuffle, "duplicate_rate": dup, "warnings": warn,
           "top_single_feature": single.head(10).to_dict(orient="records")}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{dataset}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    single.to_csv(out_dir / f"{dataset}_single_feature.csv", index=False)
    dup_class.to_csv(out_dir / f"{dataset}_duplicates_by_class.csv", index=False)
    lines = [
        f"## {dataset}",
        "",
        f"- EDA sürümü: {ds_cfg.get('eda_version')}",
        f"- Test görünümleri: {sizes}",
        f"- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {shuffle}",
        f"- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {dup}",
        "",
        "**Uyarılar:** " + ("; ".join(warn) if warn else "yok"),
        "",
        "Held-out test sınıfları: " + (", ".join(f"{k} ({v:,})" for k, v in classes.get("heldout", {}).items()) or "yok"),
        "",
        "Within test sınıfları: " + (", ".join(f"{k} ({v:,})" for k, v in classes.get("within", {}).items()) or "yok"),
        "",
        "En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):",
        "",
        md(single.head(10)),
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A4 teşhis: label shuffle, tek feature, train kopyası oranı")
    ap.add_argument("--config", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--datasets", nargs="+")
    ap.add_argument("--out", default="results/diagnostics")
    ap.add_argument("--cap", type=int, default=300_000)
    a = ap.parse_args(argv)
    cfg = data.load_config(a.config)
    out_dir = Path(a.out)

    def log(msg):
        print(msg, flush=True)

    parts = ["# A4 teşhis raporu", ""]
    for ds in a.datasets or list(cfg["datasets"]):
        log(f"== {ds}")
        ds_cfg = data.sync_features(a.data_root, ds, cfg["datasets"][ds], log)
        parts.append(diagnose(ds, ds_cfg, a.data_root, out_dir, cfg["seed"], a.cap, log))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "diagnostics.md"
    previous = target.read_text(encoding="utf-8") if target.exists() else ""
    names = set(a.datasets or cfg["datasets"])
    kept = [b for b in previous.split("\n## ")[1:] if b.split("\n", 1)[0].strip() not in names]
    text = "\n".join(parts) + ("\n## " + "\n## ".join(kept) if kept else "")
    target.write_text(text, encoding="utf-8")
    log(f"yazıldı: {target}")


if __name__ == "__main__":
    main()
