import argparse
import time
import warnings
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from a4 import data as a4data

from . import explain, metrics
from .common import (INJ, dataset_cfg, discover, feature_flags, fixed_columns, jdump, load_json, load_split,
                     macro_f1, ranks, share, split_half, task_index, task_xy)

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)


def settings(cfg, quick):
    s = {
        "sample_rows": cfg["sample"]["rows"],
        "min_per_class": cfg["sample"]["min_per_class"],
        "shap_rows": dict(cfg["shap"]["rows"]),
        "perm_rows": cfg["permutation"]["rows"],
        "n_repeats": cfg["permutation"]["n_repeats"],
        "lime_rows": cfg["lime"]["rows"],
        "lime_num_samples": cfg["lime"]["num_samples"],
        "local_rows": dict(cfg["local_stability"]["rows"]),
    }
    if quick:
        q = cfg["quick"]
        s.update(sample_rows=q["sample_rows"], min_per_class=min(s["min_per_class"], q["sample_rows"]),
                 perm_rows=q["permutation_rows"], n_repeats=q["n_repeats"], lime_rows=q["lime_rows"],
                 lime_num_samples=q["lime_num_samples"])
        s["shap_rows"] = {k: min(v, q["shap_rows"]) for k, v in s["shap_rows"].items()}
        s["local_rows"] = {k: min(v, q["local_rows"]) for k, v in s["local_rows"].items()}
    return s


def long_table(glob, features, fp, sc):
    rows = []
    for m, imp in glob.items():
        sh, rk = share(imp), ranks(imp)
        for j, f in enumerate(features):
            rows.append({"method": m, "feature": f, "importance": float(imp[j]), "share": float(sh[j]),
                         "rank": int(rk[j]), "fingerprint": bool(fp[j]), "shortcut": bool(sc[j])})
    return pd.DataFrame(rows)


def trained_with(model_path):
    env = Path(model_path).parent / "env.json"
    e = load_json(env) if env.exists() else {}
    return {k: e.get(k) for k in ("sklearn", "lightgbm", "interpret", "numpy", "python")}


def explained_with():
    import shap
    import sklearn
    from a4.run import _version
    return {"sklearn": sklearn.__version__, "shap": shap.__version__, "interpret": _version("interpret-core", "interpret"),
            "numpy": np.__version__}


def explain_one(r, ds_cfg, val, cfg, st, methods, out, log):
    seed = cfg["seed"]
    rng = np.random.default_rng(seed)
    with warnings.catch_warnings(record=True) as load_warn:
        warnings.simplefilter("always")
        bundle = joblib.load(r["path"])
    model, pp, classes, feats = bundle["model"], bundle["preprocessor"], list(bundle["classes"]), list(bundle["features"])
    if r["model"] == "rf" and hasattr(model, "n_jobs"):
        model.n_jobs = 1
    binary = r["task"] == "binary"
    name = r["model"]
    X, y, labels = task_xy(val, ds_cfg, r["task"], r["variant"], r["policy"], classes, feats)
    if len(y) == 0:
        log("    val'de satır yok, atlandı")
        return None
    s = task_index(labels, y, binary, st["sample_rows"], st["min_per_class"], rng)
    Xs, ys, ls = X.iloc[s], y[s], labels[s]

    def pick(n, r=rng):
        return task_index(ls, ys, binary, n, 0, r)

    A = pp.transform(Xs)
    pred = model.predict(A)
    kbg = None
    if name in explain.KERNEL_SHAP:
        kbg = A[pick(cfg["shap"].get("kernel_background", 50))]
    base_f1 = macro_f1(ys, pred)
    med = pp.transform(pd.DataFrame([[np.nan] * len(pp.columns_)], columns=pp.columns_))[0]
    fp, sc = feature_flags(feats, ds_cfg)
    topk_n = cfg["topk"]
    glob, halves, timing, warn = {}, {}, {}, []
    per_class = []
    phi = None
    res = {"dataset": r["dataset"], "run": r["run"], "task": r["task"], "variant": r["variant"],
           "policy": r["policy"], "model": name, "version": cfg["version"], "explain_split": cfg["explain_split"],
           "n_val": int(len(y)), "n_sample": int(len(ys)), "n_features": len(feats), "classes": classes,
           "sample_label_counts": pd.Series(ls).value_counts().to_dict(), "sample_f1": base_f1,
           "has_cue": INJ in feats, "trained_with": trained_with(r["path"]), "explained_with": explained_with(),
           "load_warnings": sorted({f"{w.category.__name__}: {str(w.message)[:200]}" for w in load_warn})}

    if "model" in methods:
        imp = explain.model_importance(name, model, feats)
        if imp is not None:
            glob["model"] = imp

    if "shap" in methods:
        t0 = time.perf_counter()
        rows = rng.permutation(pick(st["shap_rows"].get(name, 500)))
        phi, n_used = explain.shap_budget(name, model, A[rows], binary, cfg["shap"]["time_budget_s"], background=kbg)
        if n_used < len(rows):
            msg = f"SHAP süre sınırı ({cfg['shap']['time_budget_s']}s): {len(rows)} satırdan {n_used} satır açıklandı"
            warn.append(msg)
            log(f"    NOT {msg}")
            rows = rows[:n_used]
        glob["shap"] = explain.shap_global(phi)
        h1, h2 = split_half(ls[rows], rng)
        halves["shap"] = metrics.half_stability(explain.shap_global(phi[h1]), explain.shap_global(phi[h2]), topk_n)
        for u in np.unique(ls[rows]):
            if binary:
                o = 0
            elif u in classes:
                o = classes.index(u)
            else:
                continue
            m = ls[rows] == u
            v = explain.shap_rows(phi, np.where(m)[0], o)
            sh, rk = share(v), ranks(v)
            for j, f in enumerate(feats):
                per_class.append({"class": u, "n": int(m.sum()), "feature": f, "mean_abs_shap": float(v[j]),
                                  "share": float(sh[j]), "rank": int(rk[j]), "fingerprint": bool(fp[j]),
                                  "shortcut": bool(sc[j])})
        np.savez_compressed(out / "shap_local.npz", phi=phi.astype(np.float16), y=ys[rows], pred=pred[rows],
                            labels=ls[rows].astype(str), features=np.array(feats, dtype=str))
        res["shap_rows"] = int(len(rows))
        timing["shap"] = round(time.perf_counter() - t0, 2)

    if "permutation" in methods:
        t0 = time.perf_counter()
        rows = pick(st["perm_rows"])
        imp, _ = explain.permutation(model, A[rows], ys[rows], st["n_repeats"], rng)
        glob["permutation"] = imp
        h1, h2 = split_half(ls[rows], rng)
        i1, _ = explain.permutation(model, A[rows][h1], ys[rows][h1], st["n_repeats"], rng)
        i2, _ = explain.permutation(model, A[rows][h2], ys[rows][h2], st["n_repeats"], rng)
        halves["permutation"] = metrics.half_stability(i1, i2, topk_n)
        res["permutation_rows"] = int(len(rows))
        timing["permutation"] = round(time.perf_counter() - t0, 2)

    if "lime" in methods and name in cfg["lime"]["models"]:
        t0 = time.perf_counter()
        rows = pick(st["lime_rows"])
        bg_n = cfg["lime"]["background_per_class"] * max(len(np.unique(ys)), 2)
        bg = A[task_index(ls, ys, True, bg_n, 0, rng)].astype(np.float64)
        labs = np.ones(len(rows), dtype=int) if binary else pred[rows]
        h1, h2 = split_half(ls[rows], rng)
        for key, lc in cfg["lime"]["settings"].items():
            try:
                W = explain.lime_weights(model, A, rows, labs, bg, feats, classes, lc["discretize_continuous"],
                                         st["lime_num_samples"], seed)
                glob[key] = np.abs(W).mean(axis=0)
                halves[key] = metrics.half_stability(np.abs(W[h1]).mean(axis=0), np.abs(W[h2]).mean(axis=0), topk_n)
            except Exception as e:
                warn.append(f"{key} hata: {type(e).__name__}: {e}")
                log(f"    UYARI {key}: {type(e).__name__}: {e}")
        res["lime_rows"] = int(len(rows))
        res["lime_background"] = int(len(bg))
        timing["lime"] = round(time.perf_counter() - t0, 2)

    res["methods"] = sorted(glob)
    if INJ in feats:
        j = feats.index(INJ)
        W = A.copy()
        W[:, j] = A[rng.permutation(len(A)), j]
        p2 = model.predict(W)
        res["cue_flip_rate"] = float(np.mean(p2 != pred))
        res["cue_shuffle_f1_drop"] = base_f1 - macro_f1(ys, p2)
        res["cue_rank"] = {m: metrics.cue_rank(v, feats, INJ) for m, v in glob.items()}
        res["cue_share"] = {m: float(share(v)[j]) for m, v in glob.items()}

    t0 = time.perf_counter()
    res["faithfulness"] = []
    for m, imp in glob.items():
        for k in cfg["faithfulness"]["k"]:
            f = metrics.faithfulness(model, A, ys, imp, k, med, rng, cfg["faithfulness"]["random_repeats"])
            if f is not None:
                res["faithfulness"].append({"method": m, **f})
    timing["faithfulness"] = round(time.perf_counter() - t0, 2)

    res["agreement"] = metrics.agreement(glob, topk_n)
    res["split_half"] = halves
    res["fingerprint_share"] = {m: metrics.group_share(v, fp) for m, v in glob.items()}
    res["shortcut_share"] = {m: metrics.group_share(v, sc) for m, v in glob.items()}
    res["n_fingerprint_features"] = int(fp.sum())
    res["n_shortcut_features"] = int(sc.sum())

    if phi is not None:
        t0 = time.perf_counter()
        ls_cfg = cfg["local_stability"]
        lrng = np.random.default_rng(seed + 1)
        rows = pick(st["local_rows"].get(name, 100), lrng)
        fixed = fixed_columns(Xs, ls_cfg["fixed_name_patterns"], ls_cfg["fixed_max_unique"])
        eps = ls_cfg["eps"]
        for _ in range(ls_cfg["max_halvings"] + 1):
            Xp = metrics.perturb(Xs.iloc[rows], Xs, fixed, eps, lrng)
            Ap = pp.transform(Xp)
            rate = float(np.mean(model.predict(Ap) != pred[rows]))
            if rate <= ls_cfg["max_change_rate"]:
                break
            eps /= 2
        flip = {}
        if rate > ls_cfg["max_change_rate"]:
            p0 = pred[rows]
            Xl = Xs.iloc[rows]
            for j in np.where(~fixed)[0]:
                only = np.ones(len(fixed), dtype=bool)
                only[j] = False
                fr = float(np.mean(model.predict(pp.transform(metrics.perturb(Xl, Xs, only, eps, lrng))) != p0))
                if fr > 0:
                    flip[feats[j]] = fr
            flip = dict(sorted(flip.items(), key=lambda kv: -kv[1])[:5])
            msg = (f"prediction_change_rate {rate:.3f} > {ls_cfg['max_change_rate']} (eps {eps:.4f}); "
                   f"en çok değiştiren feature'lar: {', '.join(f'{k} {v:.2f}' for k, v in flip.items()) or 'tek başına yok'}")
            warn.append(msg)
            log(f"    UYARI {msg}")
        pa, n_used = explain.shap_budget(name, model, A[rows], binary, ls_cfg["time_budget_s"], background=kbg)
        rows, Ap = rows[:n_used], Ap[:n_used]
        pb = explain.shap_values(name, model, Ap, binary, background=kbg)
        oidx = np.zeros(len(rows), dtype=int) if binary else pred[rows].astype(int)
        res["local_stability"] = {"eps": eps, "prediction_change_rate": rate, "fixed_features": int(fixed.sum()),
                                  "perturbed_features": int((~fixed).sum()), "flip_features": flip,
                                  **metrics.local_rowwise(pa, pb, oidx, topk_n)}
        timing["local_stability"] = round(time.perf_counter() - t0, 2)

    res["timing_s"] = timing
    res["warnings"] = warn
    long_table(glob, feats, fp, sc).to_csv(out / "importance.csv", index=False)
    if per_class:
        pd.DataFrame(per_class).to_csv(out / "per_class_shap.csv", index=False)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description="A5: açıklama hattı ve açıklama metrikleri (a4-v3 modelleri üzerinde)")
    ap.add_argument("--root", required=True, help="a4 sonuç klasörü, ör. results/v3/group_a")
    ap.add_argument("--data-root", default="data/processed")
    ap.add_argument("--config", default="a5/config.json")
    ap.add_argument("--a4-config")
    ap.add_argument("--out", help="varsayılan: <root>/xai (val) ya da <root>/xai_test_<view> (test)")
    ap.add_argument("--split", choices=("val", "test"),
                    help="açıklamanın hesaplanacağı split (varsayılan config'teki explain_split, yani val)")
    ap.add_argument("--view", choices=("heldout", "within", "all"), default="heldout",
                    help="--split test ile: test görünümü (varsayılan heldout)")
    ap.add_argument("--datasets", nargs="+")
    ap.add_argument("--tasks", nargs="+")
    ap.add_argument("--variants", nargs="+")
    ap.add_argument("--models", nargs="+")
    ap.add_argument("--policies", nargs="+")
    ap.add_argument("--methods", nargs="+")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args(argv)

    cfg = load_json(args.config)
    a4cfg = load_json(args.a4_config or cfg["a4_config"])
    root = Path(args.root)
    split = args.split or cfg["explain_split"]
    tag = split if split == "val" else f"test_{args.view}"
    out_root = Path(args.out) if args.out else root / ("xai" if split == "val" else f"xai_{tag}")
    cfg = {**cfg, "explain_split": "val" if split == "val" else f"test:{args.view}"}
    out_root.mkdir(parents=True, exist_ok=True)
    log_path = out_root / "run.log"

    def log(msg):
        line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    st = settings(cfg, args.quick)
    explain.KERNEL_SETTINGS["nsamples"] = (cfg["quick"].get("kernel_nsamples", "auto") if args.quick
                                           else cfg["shap"].get("kernel_nsamples", "auto"))
    methods = args.methods or cfg["methods"]
    runs = discover(root, args.datasets, args.tasks or cfg["tasks"], args.variants or cfg["variants"],
                    args.policies or cfg["policies"], args.models or cfg["models"])
    if split == "test":
        n0 = len(runs)
        runs = [r for r in runs if r["variant"] != "with_inj_spurious"]
        if n0 != len(runs):
            log(f"  test'te sahte ipucu etiketten bağımsız: {n0 - len(runs)} with_inj_spurious koşusu atlandı")
    if not runs:
        raise SystemExit(f"{root} altında model.joblib bulunamadı (a4.run --no-save-models ile mi koşuldu?)")
    log(f"A5 {cfg['version']} | {cfg['explain_split']} | {len(runs)} koşu | yöntemler {methods} | quick={args.quick}")
    def finished(r):
        return (out_root / r["dataset"] / r["run"] / r["model"] / "xai.json").exists()

    n_todo = sum(1 for r in runs if args.overwrite or not finished(r))
    skipped = len(runs) - n_todo
    log(f"  {n_todo} koşu yapılacak, {skipped} önceden bitmiş (atlanacak)")
    done = failed = 0
    t_all = time.perf_counter()
    for ds in sorted({r["dataset"] for r in runs}):
        ds_runs = [r for r in runs if r["dataset"] == ds]
        todo = [r for r in ds_runs if args.overwrite or not finished(r)]
        if not todo:
            log(f"== {ds}: {len(ds_runs)} koşunun hepsi bitmiş, atlandı")
            continue
        log(f"== {ds}: {cfg['explain_split']} yükleniyor ({len(todo)} koşu, {len(ds_runs) - len(todo)} bitmiş)")
        ds_cfg = dataset_cfg(a4cfg, args.data_root, ds, log)
        val = load_split(args.data_root, ds, ds_cfg, split)
        if split == "test":
            val = a4data.view_frame(val, args.view, ds_cfg)
            if len(val) == 0:
                log(f"  {ds}: test'te {args.view} satırı yok, atlandı")
                continue
        for r in todo:
            i = done + failed + 1
            out = out_root / ds / r["run"] / r["model"]
            out.mkdir(parents=True, exist_ok=True)
            log(f"  [{i}/{n_todo}] {ds} | {r['task']} | {r['variant']} | {r['policy']} | {r['model']}")
            t0 = time.perf_counter()
            try:
                res = explain_one(r, ds_cfg, val, cfg, st, methods, out, log)
            except Exception as e:
                failed += 1
                log(f"    HATA: {type(e).__name__}: {e}")
                continue
            if res is None:
                failed += 1
                continue
            res["total_s"] = round(time.perf_counter() - t0, 2)
            jdump(res, out / "xai.json")
            done += 1
            cr = res.get("cue_rank")
            cue = f" | ipucu sırası {cr}" if cr else ""
            loc = res.get("local_stability", {})
            ch = f" | değişim {loc['prediction_change_rate']:.1%}" if loc else ""
            log(f"    bitti {res['total_s']}s {res['timing_s']}{cue}{ch}")
        del val
    log(f"bitti: {done} yeni, {skipped} önceden bitmiş, {failed} hata | {time.perf_counter() - t_all:.0f}s")
    if failed:
        log("Hatalı koşular için yukarıdaki HATA satırlarına bak; tekrar çalıştırınca sadece eksikler koşar.")


if __name__ == "__main__":
    main()
