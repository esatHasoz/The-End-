import argparse
import warnings
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from . import data, evaluate, importance, models
from .preprocess import LabelMap, Preprocessor
from .tune import tune

warnings.filterwarnings("ignore", category=UserWarning)


def _version(*dists):
    from importlib.metadata import PackageNotFoundError, version
    for d in dists:
        try:
            return version(d)
        except PackageNotFoundError:
            continue
    return None


def env_info():
    import lightgbm
    import sklearn
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "sklearn": sklearn.__version__,
        "lightgbm": lightgbm.__version__,
        "interpret": _version("interpret-core", "interpret"),
        "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def cap_rows(X, y, n, seed):
    if n is None or len(y) <= n:
        return X, y
    rng = np.random.default_rng(seed)
    idx = np.sort(rng.choice(len(y), n, replace=False))
    return X.iloc[idx], y[idx]


def jdump(obj, path):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


KEY = ["f1_macro", "balanced_accuracy", "mcc", "fpr", "detection_recall", "recall_at_fpr_0.01",
       "pr_auc_attack", "roc_auc_attack", "n", "n_benign", "n_attack", "n_classes_eval", "evaluable"]


def view_xy(df, ds_cfg, task, variant, policy, view, keep_classes, lm):
    sub = data.view_frame(df, view, ds_cfg)
    X, y = data.make_task(sub, ds_cfg, task, variant, policy, keep_classes)
    if task == "binary":
        return X, y.astype(np.int32)
    return X, lm.transform(y)


def run_one(dataset, ds_cfg, splits, task, variant, policy, model_names, cfg, out_root, args, log):
    seed = cfg["seed"]
    if data.feature_list(ds_cfg, variant) is None:
        log(f"  ATLANDI {dataset} | {variant}: {data.skip_reason(ds_cfg, variant)}")
        return
    keep_classes, dropped = None, []
    if task == "multiclass":
        keep_classes, dropped = data.multiclass_classes(splits["train"], ds_cfg, policy, cfg.get("min_train_per_class", 50))
        if dropped:
            log(f"  {dataset} | multiclass | {policy}: train'de {cfg.get('min_train_per_class', 50)} satırdan az, "
                f"multiclass'tan çıkarıldı: {dropped}")
    Xtr, ytr = data.make_task(splits["train"], ds_cfg, task, variant, policy, keep_classes)
    Xva, yva = data.make_task(splits["val"], ds_cfg, task, variant, policy, keep_classes)
    Xtr, ytr = cap_rows(Xtr, ytr, args.max_train_rows, seed)
    lm = None
    if task == "binary":
        classes, benign_index = ["benign", "attack"], 0
        ytr_i, yva_i = ytr.astype(np.int32), yva.astype(np.int32)
    else:
        lm = LabelMap().fit(ytr, ds_cfg["benign_label"])
        classes, benign_index = lm.classes_, lm.benign_index_
        ytr_i, yva_i = lm.transform(ytr), lm.transform(yva)
    n_classes = len(classes)
    if len(np.unique(ytr_i)) < 2:
        log(f"  ATLANDI {dataset} | {task} | {variant} | {policy}: train'de tek sınıf var "
            f"(benign etiketi '{ds_cfg['benign_label']}' doğru mu?)")
        return
    tests = {v: view_xy(splits["test"], ds_cfg, task, variant, policy, v, keep_classes, lm) for v in data.VIEWS}
    unseen = []
    if task == "multiclass":
        lab = splits["test"][ds_cfg["label_col"]].astype(str)
        unseen = sorted(set(lab) - set(keep_classes) - set(ds_cfg.get("multiclass_excluded", [])))
    prepared = {}
    for name in model_names:
        mcfg = cfg["models"][name]
        if task not in mcfg.get("tasks", [task]):
            log(f"  ATLANDI {dataset} | {task} | {variant} | {name}: model sadece {mcfg['tasks']} görevinde kullanılır")
            continue
        scale = name in models.SCALED
        key = (scale, mcfg.get("transform"))
        if key not in prepared:
            pp = Preprocessor(scale=scale, transform=mcfg.get("transform")).fit(Xtr)
            prepared[key] = (pp, pp.transform(Xtr), pp.transform(Xva),
                             {v: (pp.transform(X) if len(X) else None, y) for v, (X, y) in tests.items()})
        pp, A_tr, A_va, A_te = prepared[key]
        run_name = f"{task}_{variant}" if policy == "main" else f"{task}_{variant}__{policy}"
        out = out_root / dataset / run_name / name
        if out.joinpath("metrics.json").exists() and not args.overwrite:
            log(f"  atlandı (var): {out}")
            continue
        out.mkdir(parents=True, exist_ok=True)
        sizes = " ".join(f"{v} {len(y)}" for v, (_, y) in A_te.items())
        log(f"  {dataset} | {task} | {variant} | {policy} | {name} | train {A_tr.shape} val {A_va.shape} test: {sizes}")
        t0 = time.perf_counter()
        (val_score, best_params, model, best_fit_s), grid_rows = tune(
            name, mcfg, A_tr, ytr_i, A_va, yva_i, n_classes, seed, quick=args.quick, log=log
        )
        tune_s = time.perf_counter() - t0
        vproba = model.predict_proba(A_va)
        vscore = evaluate.attack_score(vproba, benign_index)
        views = {}
        t1 = time.perf_counter()
        for v, (A, y) in A_te.items():
            if A is None:
                views[v] = None
                continue
            pred = model.predict(A)
            proba = model.predict_proba(A)
            mv, per_class, cm = evaluate.evaluate(
                y, pred, proba, classes, benign_index, val_score=vscore, val_is_attack=(yva_i != benign_index)
            )
            views[v] = mv
            jdump(mv, out / f"metrics_{v}.json")
            per_class.to_csv(out / f"per_class_{v}.csv", index=False)
            cm.to_csv(out / f"confusion_{v}.csv")
        pred_s = time.perf_counter() - t1
        main_view = "heldout" if views.get("heldout") and views["heldout"]["evaluable"] else "within"
        m = dict(views.get("heldout") or {})
        m["heldout_evaluable"] = bool(views.get("heldout") and views["heldout"]["evaluable"])
        if not m["heldout_evaluable"]:
            for k in ("f1_macro", "balanced_accuracy", "mcc", "precision_macro", "recall_macro", "roc_auc_attack",
                      "pr_auc_attack", "recall_at_fpr_0.01", "recall_at_fpr_0.001"):
                m[k] = None
        for v in ("within", "all"):
            for k in KEY:
                if views.get(v) is not None and k in views[v]:
                    m[f"{v}_{k}"] = views[v][k]
        for f in ("per_class", "confusion"):
            src = out / f"{f}_{main_view}.csv"
            if src.exists():
                (out / f"{f}.csv").write_bytes(src.read_bytes())
        imp = importance.table(name, model, list(Xtr.columns))
        if imp is not None:
            imp.to_csv(out / "feature_importance.csv", index=False)
            if data.INJ in set(imp["feature"]):
                m["inj_spurious_rank"] = int(imp.loc[imp["feature"] == data.INJ, "rank"].iloc[0])
            m["top5_features"] = imp["feature"].head(5).tolist()
        m.update({
            "dataset": dataset, "task": task, "variant": variant, "policy": policy, "model": name,
            "val_f1_macro": float(val_score), "n_train": int(len(ytr_i)), "n_val": int(len(yva_i)),
            "n_features": int(A_tr.shape[1]), "n_classes": n_classes, "classes_train": classes,
            "multiclass_dropped_small": dropped, "unseen_test_classes": unseen,
            "eda_version": ds_cfg.get("eda_version"),
        })
        jdump(m, out / "metrics.json")
        jdump({k: v for k, v in best_params.items() if k != "_"}, out / "best_params.json")
        pd.DataFrame(grid_rows).to_csv(out / "grid.csv", index=False)
        jdump({"tune_seconds": round(tune_s, 2), "best_fit_seconds": round(best_fit_s, 2),
               "predict_test_seconds": round(pred_s, 2), "grid_size": len(grid_rows)}, out / "runtime.json")
        jdump({**env_info(), "seed": seed, "config_version": cfg.get("version"), "model_set": args.model_set, "quick": args.quick,
               "max_train_rows": args.max_train_rows, "policy": policy, "features": list(Xtr.columns), "classes": classes,
               "model_cfg": {k: v for k, v in mcfg.items() if k != "grid"}}, out / "env.json")
        if not args.no_save_models:
            joblib.dump({"model": model, "preprocessor": pp, "classes": classes, "features": list(Xtr.columns)},
                        out / "model.joblib", compress=3)

        def fmt(v):
            mv = views.get(v)
            if not mv:
                return f"{v}: yok"
            return f"{v}: f1={mv['f1_macro']:.4f} mcc={mv['mcc']:.4f} fpr={mv.get('fpr')}" + ("" if mv["evaluable"] else " (tek sınıf)")
        log(f"    TEST {fmt('heldout')} | {fmt('within')} | {fmt('all')}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="A4 baseline: LR, DT, RF, LightGBM")
    ap.add_argument("--config", required=True)
    ap.add_argument("--data-root", required=True, help="data/processed: <dataset>/{train,val,test}.parquet")
    ap.add_argument("--out", default="results/baseline")
    ap.add_argument("--datasets", nargs="+")
    ap.add_argument("--tasks", nargs="+")
    ap.add_argument("--variants", nargs="+")
    ap.add_argument("--models", nargs="+")
    ap.add_argument("--max-train-rows", type=int)
    ap.add_argument("--quick", action="store_true", help="her modelde sadece ilk grid kombinasyonu")
    ap.add_argument("--no-save-models", action="store_true", help="model.joblib kaydetme (varsayılan: kaydeder, XAI için gerekli)")
    ap.add_argument("--policies", nargs="+", help="main ve/veya with_flagged")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--model-set", default="models",
                    help="config'teki model bölümü: models (A4: LR, DT, RF, LightGBM) ya da a6_models (A6: EBM, MLP, IF)")
    args = ap.parse_args(argv)

    cfg = data.load_config(args.config)
    if args.model_set not in cfg:
        raise SystemExit(f"config'te '{args.model_set}' bölümü yok")
    cfg = {**cfg, "models": cfg[args.model_set]}
    out_root = Path(args.out)
    out_root.mkdir(parents=True, exist_ok=True)
    log_path = out_root / "run.log"

    def log(msg):
        line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    datasets = args.datasets or list(cfg["datasets"])
    tasks = args.tasks or cfg["tasks"]
    variants = args.variants or cfg["variants"]
    model_names = args.models or list(cfg["models"])
    unknown = [m for m in model_names if m not in cfg["models"]]
    if unknown:
        raise SystemExit(f"'{args.model_set}' bölümünde olmayan model: {unknown}. "
                         "EBM/MLP/IF için --model-set a6_models ekle.")
    policies = args.policies or cfg.get("label_policies", ["main"])
    for ds in datasets:
        ds_cfg = data.sync_features(args.data_root, ds, cfg["datasets"][ds], log)
        log(f"== {ds}: yükleniyor")
        splits = data.load_dataset(args.data_root, ds, ds_cfg)
        for policy in policies:
            if policy == "with_flagged" and not data.flagged_mask(splits["train"][ds_cfg["label_col"]], ds_cfg).any():
                log(f"  {ds}: veride flagged satır yok, with_flagged atlandı")
                continue
            for task in tasks:
                for variant in variants:
                    run_one(ds, ds_cfg, splits, task, variant, policy, model_names, cfg, out_root, args, log)
        del splits
    log("bitti")


if __name__ == "__main__":
    main()
