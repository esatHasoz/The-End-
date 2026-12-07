import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from .data import INJ, SPLITS, load_config


def inspect(paths):
    for kind, p in paths.items():
        if not p.exists():
            print(f"  {kind}: YOK ({p})")
            continue
        pf = pq.ParquetFile(p)
        print(f"  {kind}: {p.name} rows={pf.metadata.num_rows}")
        for f in pf.schema_arrow:
            print(f"      {f.name}: {f.type}")
        print(pf.read_row_group(0).slice(0, 3).to_pandas().to_string(max_cols=12))


def index_by_key(df, key, n_ref, what):
    if key in df.columns:
        return df.set_index(key)
    if len(df) != n_ref:
        raise ValueError(f"{what}: '{key}' sütunu yok ve satır sayısı clean ile aynı değil ({len(df)} vs {n_ref}). "
                         f"--inspect ile sütunlara bakıp config.export.key'i düzeltin.")
    return df


def pick_col(df, candidates, what, exclude=()):
    for c in candidates:
        if c in df.columns:
            return c
    rest = [c for c in df.columns if c not in exclude]
    if len(rest) == 1:
        return rest[0]
    raise KeyError(f"{what}: sütun bulunamadı. Adaylar {candidates}, mevcut {list(df.columns)}")


def sampled_keys(si, key, split_of):
    if key in si.columns:
        return set(si[key].to_numpy())
    if si.shape[1] == 1 and pd.api.types.is_integer_dtype(si.iloc[:, 0]):
        return set(si.iloc[:, 0].to_numpy())
    bool_cols = [c for c in si.columns if pd.api.types.is_bool_dtype(si[c])]
    if len(bool_cols) == 1 and len(si) == len(split_of):
        return set(split_of.index[si[bool_cols[0]].to_numpy()])
    raise KeyError(f"sample_index yorumlanamadı, sütunlar: {list(si.columns)}")


def multiclass_injection(labels, split, strength, seed):
    rng = np.random.default_rng(seed)
    classes = sorted(labels.astype(str).unique())
    code = labels.astype(str).map({c: i for i, c in enumerate(classes)}).to_numpy()
    inj = np.empty(len(labels), dtype=np.float32)
    trval = split.isin(["train", "val"]).to_numpy()
    keep = rng.random(len(labels)) < strength
    rand = rng.integers(0, len(classes), len(labels))
    inj[trval] = np.where(keep[trval], code[trval], rand[trval])
    tr_codes = code[(split == "train").to_numpy()]
    te = (split == "test").to_numpy()
    inj[te] = rng.choice(tr_codes, te.sum())
    return inj + rng.normal(0, 0.1, len(labels)).astype(np.float32)


def eda_features(ds, ds_cfg, eda_root, warn):
    p = Path(eda_root) / ds / "drop_cols.json"
    if not p.exists():
        raise FileNotFoundError(f"{p} yok")
    j = json.loads(p.read_text(encoding="utf-8"))
    extra = set(ds_cfg.get("extra_drop", [])) | set(j.get("review_manually", []))
    feats = [f for f in j["model_features"] if f not in extra]
    a, b = set(feats), set(ds_cfg.get("features", []))
    if b and a != b:
        warn(f"{ds}: config feature listesi EDA'dan farklı, EDA'daki kullanılacak. "
             f"sadece EDA'da: {sorted(a - b)}; sadece config'te: {sorted(b - a)}")
    mp = Path(eda_root) / ds / "manifest.json"
    label_col, benign = ds_cfg["label_col"], ds_cfg["benign_label"]
    if mp.exists():
        args = json.loads(mp.read_text(encoding="utf-8")).get("args", {})
        if args.get("label_col") and args["label_col"] != label_col:
            warn(f"{ds}: label sütunu EDA'da '{args['label_col']}', config'te '{label_col}'; EDA'daki kullanılacak")
            label_col = args["label_col"]
        if args.get("benign_label") and args["benign_label"] != benign:
            warn(f"{ds}: benign etiketi EDA'da '{args['benign_label']}', config'te '{benign}'; EDA'daki kullanılacak")
            benign = args["benign_label"]
    fp = [f for f in ds_cfg.get("fingerprint_features", []) if f in a]
    if not fp:
        warn(f"{ds}: fingerprint sütunlarından hiçbiri feature'larda yok; no_fingerprint varyantı atlanacak. "
             f"config'teki listeyi bu setin sütun adlarına göre güncelleyin.")
    sc = [f for f in ds_cfg.get("shortcut_features", []) if f in a]
    missing_sc = [f for f in ds_cfg.get("shortcut_features", []) if f not in a]
    if missing_sc:
        warn(f"{ds}: shortcut listesindeki şu sütunlar feature'larda yok: {missing_sc}")
    return feats, fp, sc, label_col, benign


def check_counts(ds, label_col, frames, eda_results, warn):
    p = Path(eda_results) / ds / "sampling_config.json"
    if not p.exists():
        warn(f"{ds}: sampling_config.json yok, sınıf sayıları EDA ile karşılaştırılmadı")
        return {}
    sc = json.loads(p.read_text(encoding="utf-8"))
    diff = {}
    for s in SPLITS:
        exp = sc.get(s, {}).get("per_class_after") or {}
        got = frames[s][label_col].astype(str).value_counts().to_dict()
        bad = {c: (got.get(c, 0), n) for c, n in exp.items() if got.get(c, 0) != n}
        if bad:
            diff[s] = bad
            warn(f"{ds}/{s}: EDA sayılarıyla uyuşmayan sınıflar (export, EDA): {bad}")
    return diff


def export_one(ds, ds_cfg, ecfg, eda_root, out_root, seed, warn):
    base = Path(eda_root) / ds
    feats, fp, sc, label_col, benign = eda_features(ds, ds_cfg, eda_root, warn)
    mp = base / "manifest.json"
    manifest = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
    eda_version = manifest.get("eda_version")
    split_info = manifest.get("split_info")
    if eda_version != "eda-v3":
        warn(f"{ds}: EDA sürümü {eda_version}; episode split için önce `python -m eda.resplit` çalıştırın.")
    ds_cfg = {**ds_cfg, "label_col": label_col, "benign_label": benign}
    f = ecfg["files"]
    key = ecfg["key"]
    label_col = ds_cfg["label_col"]
    clean = pd.read_parquet(base / f["clean"])
    n = len(clean)
    clean = index_by_key(clean, key, n, "clean")
    sp = index_by_key(pd.read_parquet(base / f["splits"]), key, n, "splits")
    split_col = pick_col(sp, ecfg["split_col_candidates"], "splits")
    split = sp[split_col].astype(str).reindex(clean.index)
    if split.isna().any():
        raise ValueError(f"{ds}: {int(split.isna().sum())} satırın split'i yok")
    if "view" in sp.columns:
        view = sp["view"].astype(str).reindex(clean.index)
        segment = sp["segment"].reindex(clean.index) if "segment" in sp.columns else pd.Series(-1, index=clean.index)
    else:
        warn(f"{ds}: splits.parquet eski (eda-v2) formatta; test satırları 'within' sayılacak, held-out görünüm olmayacak.")
        view = pd.Series(np.where(split == "test", "within", ""), index=clean.index)
        segment = pd.Series(-1, index=clean.index)
    si = pd.read_parquet(base / f["sample_index"])
    keys = sampled_keys(si, key, split)
    in_sample = pd.Series(clean.index.isin(list(keys)), index=clean.index)
    if ds_cfg.get("inject_mode") == "multiclass":
        inj = pd.Series(multiclass_injection(clean[label_col], split, ecfg["inject_strength"], seed), index=clean.index)
    else:
        ij = index_by_key(pd.read_parquet(base / f["injected"]), key, n, "injected_feature")
        inj = ij[pick_col(ij, [INJ], "injected_feature")].reindex(clean.index)
        if inj.isna().any():
            raise ValueError(f"{ds}: {int(inj.isna().sum())} satırda inj_spurious eksik")
    conf_col = ecfg["conflicting_col"]
    conflicting = clean[conf_col].astype(bool) if conf_col in clean.columns else None
    if conflicting is None:
        warn(f"{ds}: '{conf_col}' sütunu yok, conflicting satırlar çıkarılamadı")
    keep_cols = [c for c in feats if c in clean.columns]
    missing = [c for c in feats if c not in clean.columns]
    if missing:
        raise KeyError(f"{ds}: clean.parquet'te olmayan feature'lar: {missing}")
    frames, report = {}, {"dataset": ds, "rows_clean": n}
    for s in SPLITS:
        m = (split == s)
        if s in ("train", "val"):
            m &= in_sample
        df = clean.loc[m, keep_cols + [label_col]].copy()
        df[INJ] = inj[m].astype(np.float32).to_numpy()
        df["_view"] = view[m].to_numpy()
        df["_segment"] = segment[m].astype("int64").to_numpy()
        if conflicting is not None:
            df[conf_col] = conflicting[m].to_numpy()
        df[key] = df.index
        frames[s] = df.reset_index(drop=True)
    present = set(frames["train"][label_col].astype(str).unique())
    ci = [c for c in present if c.lower() == str(benign).lower()]
    if benign not in present and len(ci) == 1:
        benign = ci[0]
        ds_cfg = {**ds_cfg, "benign_label": benign}
    if ds_cfg["benign_label"] not in present:
        warn(f"{ds}: benign etiketi '{ds_cfg['benign_label']}' train'de yok (mevcut: {sorted(present)[:8]}). "
             f"Binary görevde her şey saldırı sayılır; manifest/config'i düzeltin.")
    report["count_mismatch_vs_eda"] = check_counts(ds, label_col, frames, eda_root, warn)
    out = Path(out_root) / ds
    out.mkdir(parents=True, exist_ok=True)
    (out / "features.json").write_text(json.dumps({"features": feats, "fingerprint_features": fp,
                                                    "shortcut_features": sc, "label_col": label_col,
                                                    "benign_label": benign, "eda_version": eda_version,
                                                    "split_info": split_info},
                                                   indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    report["n_features"] = len(feats)
    report["fingerprint_features"] = fp
    for s in SPLITS:
        df = frames[s]
        before = len(df)
        if s in ("train", "val") and conflicting is not None and ecfg["drop_conflicting_trainval"]:
            df = df[~df[conf_col]]
        report[s] = {"rows": int(len(df)), "conflicting_dropped": int(before - len(df)),
                     "per_class": df[label_col].astype(str).value_counts().to_dict()}
        if s == "test":
            report[s]["per_view"] = df["_view"].value_counts().to_dict()
            report[s]["per_class_heldout"] = df.loc[df["_view"] == "heldout", label_col].astype(str).value_counts().to_dict()
        if s in ("train", "val"):
            att = (df[label_col].astype(str) != ds_cfg["benign_label"]).astype(float)
            report[s]["inj_agreement_binary"] = float(((df[INJ] > 0.5).astype(float) == att).mean()) if ds_cfg.get("inject_mode") != "multiclass" else None
        df.to_parquet(out / f"{s}.parquet", index=False)
    report["inject_mode"] = ds_cfg.get("inject_mode", "eda")
    (out / "export_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="EDA çıktılarından data/processed/<dataset>/{train,val,test}.parquet üretir")
    ap.add_argument("--config", required=True)
    ap.add_argument("--eda-root", required=True, help="EDA çıktı klasörü (results/eda): <dataset>/clean.parquet, splits.parquet, sample_index.parquet, injected_feature.parquet, drop_cols.json, sampling_config.json")
    ap.add_argument("--out", default="data/processed")
    ap.add_argument("--datasets", nargs="+")
    ap.add_argument("--inspect", action="store_true", help="sadece dosya şemalarını göster")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    ecfg = cfg["export"]
    warnings = []

    def warn(msg):
        warnings.append(msg)
        print(f"UYARI: {msg}", flush=True)

    for ds in args.datasets or list(cfg["datasets"]):
        ds_cfg = cfg["datasets"][ds]
        paths = {k: Path(args.eda_root) / ds / v for k, v in ecfg["files"].items()}
        print(f"== {ds}")
        if args.inspect:
            inspect(paths)
            continue
        r = export_one(ds, ds_cfg, ecfg, args.eda_root, args.out, cfg["seed"], warn)
        pv = r["test"].get("per_view", {})
        print(f"  {r['n_features']} feature | train {r['train']['rows']} (conflicting -{r['train']['conflicting_dropped']}) | "
              f"val {r['val']['rows']} (-{r['val']['conflicting_dropped']}) | test {r['test']['rows']} "
              f"(heldout {pv.get('heldout', 0)}, within {pv.get('within', 0)})")
    if warnings:
        print(f"\n{len(warnings)} uyarı. Ayrıntı: her dataset'in export_report.json dosyası.")


if __name__ == "__main__":
    main()
