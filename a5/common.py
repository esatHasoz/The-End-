import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import f1_score

from a4 import data as a4data

INJ = a4data.INJ
TASKS = ("binary", "multiclass")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def jdump(obj, path):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=_default), encoding="utf-8")


def _default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        v = float(o)
        return None if not math.isfinite(v) else v
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def clean(v):
    if v is None:
        return None
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def parse_run_name(run_name):
    base, _, policy = run_name.partition("__")
    task, _, variant = base.partition("_")
    if task not in TASKS or not variant:
        return None
    return task, variant, policy or "main"


def run_name(task, variant, policy):
    return f"{task}_{variant}" if policy == "main" else f"{task}_{variant}__{policy}"


def discover(root, datasets=None, tasks=None, variants=None, policies=None, models=None):
    out = []
    for p in sorted(Path(root).glob("*/*/*/model.joblib")):
        model, run, ds = p.parent.name, p.parent.parent.name, p.parent.parent.parent.name
        parsed = parse_run_name(run)
        if parsed is None:
            continue
        task, variant, policy = parsed
        if datasets and ds not in datasets:
            continue
        if tasks and task not in tasks:
            continue
        if variants and variant not in variants:
            continue
        if policies and policy not in policies:
            continue
        if models and model not in models:
            continue
        out.append({"dataset": ds, "run": run, "task": task, "variant": variant, "policy": policy,
                    "model": model, "path": p})
    return out


def dataset_cfg(a4cfg, data_root, dataset, log=print):
    if dataset not in a4cfg["datasets"]:
        raise KeyError(f"{dataset} a4 config'te yok")
    return a4data.sync_features(data_root, dataset, a4cfg["datasets"][dataset], log)


def load_split(data_root, dataset, ds_cfg, split):
    p = Path(data_root) / dataset / f"{split}.parquet"
    if not p.exists():
        raise FileNotFoundError(f"{p} yok")
    available = set(pq.read_schema(p).names)
    cols = [c for c in a4data.needed_columns(ds_cfg) if c in available]
    df = pd.read_parquet(p, columns=cols)
    num = [c for c in df.columns if c not in (ds_cfg["label_col"], a4data.VIEW)]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce").astype(np.float32)
    return df


def task_xy(df, ds_cfg, task, variant, policy, classes, features):
    keep = classes if task == "multiclass" else None
    X, y = a4data.make_task(df, ds_cfg, task, variant, policy, keep)
    labels = df.loc[X.index, ds_cfg["label_col"]].astype(str).to_numpy()
    X = X[features]
    if task == "binary":
        yi = np.asarray(y, dtype=np.int32)
    else:
        idx = {c: i for i, c in enumerate(classes)}
        yi = np.array([idx[v] for v in y], dtype=np.int32)
    return X, yi, labels


def stratified_index(groups, n_total, min_per_class, rng, pool=None):
    groups = np.asarray(groups)
    pool = np.arange(len(groups)) if pool is None else np.asarray(pool)
    if len(pool) == 0:
        return pool
    g = groups[pool]
    uniq = np.unique(g)
    quota = max(int(math.ceil(n_total / max(len(uniq), 1))), min_per_class)
    chosen = []
    for u in uniq:
        idx = pool[g == u]
        if len(idx) > quota:
            idx = rng.choice(idx, quota, replace=False)
        chosen.append(idx)
    return np.sort(np.concatenate(chosen))


def task_index(labels, y, binary, n_total, min_per_class, rng, pool=None):
    labels = np.asarray(labels)
    pool = np.arange(len(labels)) if pool is None else np.asarray(pool)
    if not binary:
        return stratified_index(labels, n_total, min_per_class, rng, pool)
    y = np.asarray(y)
    half = max(n_total // 2, 1)
    ben = pool[y[pool] == 0]
    att = pool[y[pool] != 0]
    if len(ben) > half:
        ben = rng.choice(ben, half, replace=False)
    att = stratified_index(labels, half, 0, rng, att) if len(att) else att
    return np.sort(np.concatenate([ben, att]))


def split_half(groups, rng):
    groups = np.asarray(groups)
    a, b = [], []
    for u in np.unique(groups):
        idx = rng.permutation(np.where(groups == u)[0])
        h = len(idx) // 2
        a.append(idx[:h])
        b.append(idx[h:])
    return np.sort(np.concatenate(a)), np.sort(np.concatenate(b))


def macro_f1(y, pred):
    labels = sorted(set(np.asarray(y).tolist()))
    return float(f1_score(y, pred, labels=labels, average="macro", zero_division=0))


def ranks(imp):
    imp = np.nan_to_num(np.asarray(imp, dtype=float), nan=0.0)
    return rankdata(-imp, method="max").astype(int)


def topk(imp, k):
    imp = np.nan_to_num(np.asarray(imp, dtype=float), nan=-np.inf)
    return np.argsort(-imp, kind="stable")[:k]


def spearman(a, b):
    a = np.nan_to_num(np.asarray(a, dtype=float))
    b = np.nan_to_num(np.asarray(b, dtype=float))
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
        return None
    r = spearmanr(a, b).statistic
    return clean(r)


def overlap(a, b, k):
    k = min(k, len(a))
    if k == 0:
        return None
    return len(set(topk(a, k)) & set(topk(b, k))) / k


def share(imp):
    v = np.clip(np.nan_to_num(np.asarray(imp, dtype=float)), 0, None)
    s = v.sum()
    return v / s if s > 0 else np.zeros_like(v)


def wilson(k, n, z=1.96):
    if not n:
        return None, None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def slog(x):
    return np.sign(x) * np.log1p(np.abs(x))


def islog(z):
    return np.sign(z) * np.expm1(np.abs(z))


def fixed_columns(X, patterns, max_unique):
    out = []
    pats = [p.lower() for p in patterns]
    for c in X.columns:
        if c == INJ:
            out.append(False)
            continue
        v = X[c].to_numpy(dtype=float)
        v = v[np.isfinite(v)]
        is_int = len(v) == 0 or bool(np.all(np.equal(np.mod(v, 1), 0)))
        name = re.sub(r"\s+", "", c.lower())
        named = any(p in name for p in pats)
        few = len(np.unique(v)) <= max_unique
        out.append(bool(is_int and (named or few)))
    return np.array(out, dtype=bool)


def feature_flags(features, ds_cfg):
    fp = set(ds_cfg.get("fingerprint_features", []))
    sc = set(ds_cfg.get("shortcut_features", [])) | fp
    return (np.array([f in fp for f in features], dtype=bool),
            np.array([f in sc for f in features], dtype=bool))
