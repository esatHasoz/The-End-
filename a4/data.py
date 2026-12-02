import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

INJ = "inj_spurious"
SPLITS = ("train", "val", "test")
VARIANTS = ("no_inject", "with_inj_spurious", "no_fingerprint")
POLICIES = ("main", "with_flagged")


def load_config(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_split(data_root, dataset, split, columns=None):
    p = Path(data_root) / dataset / f"{split}.parquet"
    if not p.exists():
        raise FileNotFoundError(f"{p} yok. Önce `python -m a4.export` çalıştırılmalı.")
    return pd.read_parquet(p, columns=columns)


def needed_columns(ds_cfg):
    return list(dict.fromkeys(ds_cfg["features"] + [INJ, ds_cfg["label_col"]]))


def sync_features(data_root, dataset, ds_cfg, log=print):
    p = Path(data_root) / dataset / "features.json"
    if not p.exists():
        log(f"  UYARI: {p} yok, config'teki feature listesi kullanılıyor")
        return ds_cfg
    j = json.loads(p.read_text(encoding="utf-8"))
    if set(j["features"]) != set(ds_cfg.get("features", [])):
        log(f"  {dataset}: feature listesi export'tan alındı ({len(j['features'])} feature)")
    out = {**ds_cfg, "features": j["features"], "fingerprint_features": j["fingerprint_features"]}
    for k in ("label_col", "benign_label"):
        if j.get(k):
            out[k] = j[k]
    return out


def load_dataset(data_root, dataset, ds_cfg):
    out = {}
    for s in SPLITS:
        p = Path(data_root) / dataset / f"{s}.parquet"
        available = set(pq.read_schema(p).names)
        cols = [c for c in needed_columns(ds_cfg) if c in available]
        df = load_split(data_root, dataset, s, columns=cols)
        num = [c for c in df.columns if c != ds_cfg["label_col"]]
        df[num] = df[num].apply(pd.to_numeric, errors="coerce").astype(np.float32)
        out[s] = df
    missing = [c for c in ds_cfg["features"] if c not in out["train"].columns]
    if missing:
        raise KeyError(f"{dataset}: split dosyalarında olmayan feature'lar: {missing}")
    return out


def flagged_mask(labels, ds_cfg):
    labels = labels.astype(str)
    m = labels.isin(ds_cfg.get("flagged_classes", []))
    for suf in ds_cfg.get("flagged_suffixes", []):
        m |= labels.str.endswith(suf)
    return m.to_numpy()


def feature_list(ds_cfg, variant):
    feats = list(ds_cfg["features"])
    if variant == "no_inject":
        return feats
    if variant == "with_inj_spurious":
        return feats + [INJ]
    if variant == "no_fingerprint":
        fp = set(ds_cfg.get("fingerprint_features", []))
        if not fp:
            return None
        return [f for f in feats if f not in fp]
    raise ValueError(variant)


def make_task(df, ds_cfg, task, variant, policy="main"):
    label = df[ds_cfg["label_col"]].astype(str)
    feats = feature_list(ds_cfg, variant)
    if INJ in feats and INJ not in df.columns:
        raise KeyError(f"{INJ} sütunu split dosyasında yok")
    keep = np.ones(len(df), dtype=bool)
    if policy == "main":
        keep &= ~flagged_mask(label, ds_cfg)
    elif policy != "with_flagged":
        raise ValueError(policy)
    if task == "binary":
        y = (label[keep] != ds_cfg["benign_label"]).astype(np.int8).to_numpy()
    elif task == "multiclass":
        keep &= (~label.isin(ds_cfg.get("multiclass_excluded", []))).to_numpy()
        y = label[keep].to_numpy()
    else:
        raise ValueError(task)
    return df.loc[keep, feats], y
