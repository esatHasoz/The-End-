import itertools

import numpy as np

from .common import islog, macro_f1, overlap, ranks, share, slog, spearman, topk


def faithfulness(model, A, y, imp, k, med, rng, repeats):
    F = A.shape[1]
    if k >= F:
        return None
    base = macro_f1(y, model.predict(A))

    def drop(cols):
        W = A.copy()
        W[:, cols] = med[cols]
        return base - macro_f1(y, model.predict(W))

    d_top = drop(topk(imp, k))
    d_rand = float(np.mean([drop(rng.choice(F, k, replace=False)) for _ in range(repeats)]))
    return {"k": k, "base_f1": base, "drop_top": d_top, "drop_random": d_rand, "faithfulness": d_top - d_rand}


def agreement(glob, k):
    out = []
    for a, b in itertools.combinations(sorted(glob), 2):
        out.append({"a": a, "b": b, "spearman": spearman(glob[a], glob[b]), f"top{k}_overlap": overlap(glob[a], glob[b], k)})
    return out


def half_stability(a, b, k):
    return {"spearman": spearman(a, b), f"top{k}_overlap": overlap(a, b, k)}


def group_share(imp, mask):
    return float(share(imp)[mask].sum()) if len(imp) else None


def cue_rank(imp, features, cue):
    if cue not in features:
        return None
    return int(ranks(imp)[list(features).index(cue)])


def perturb(X, ref, fixed, eps, rng):
    V = X.to_numpy(dtype=float)
    R = ref.to_numpy(dtype=float)
    Z = slog(V)
    ZR = slog(R)
    ZR = np.where(np.isfinite(ZR) & (R != 0), ZR, np.nan)
    with np.errstate(all="ignore"):
        q75, q25 = np.nanpercentile(ZR, 75, axis=0), np.nanpercentile(ZR, 25, axis=0)
        lo, hi = np.nanmin(np.where(np.isfinite(R), R, np.nan), axis=0), np.nanmax(np.where(np.isfinite(R), R, np.nan), axis=0)
    scale = np.nan_to_num(q75 - q25, nan=0.0, posinf=0.0, neginf=0.0)
    lo, hi = np.nan_to_num(lo, nan=-np.inf), np.nan_to_num(hi, nan=np.inf)
    noise = rng.normal(0.0, 1.0, Z.shape) * (eps * scale)[None, :]
    noise[:, fixed] = 0.0
    W = islog(Z + noise)
    W = np.clip(W, lo, hi)
    keep = ~np.isfinite(V) | (V == 0)
    keep[:, fixed] = True
    W[keep] = V[keep]
    return X.__class__(W.astype(np.float32), columns=X.columns, index=X.index)


def local_rowwise(phi_a, phi_b, out_idx, k):
    sp, ov = [], []
    for i, o in enumerate(out_idx):
        a, b = np.abs(phi_a[i, :, o]), np.abs(phi_b[i, :, o])
        s = spearman(a, b)
        if s is not None:
            sp.append(s)
        ov.append(overlap(a, b, k))
    return {"spearman_mean": float(np.mean(sp)) if sp else None,
            "spearman_median": float(np.median(sp)) if sp else None,
            f"top{k}_overlap_mean": float(np.mean(ov)) if ov else None,
            "rows": len(out_idx)}
