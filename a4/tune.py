import time

from sklearn.metrics import f1_score

from . import models


def tune(name, model_cfg, X_tr, y_tr, X_va, y_va, n_classes, seed, quick=False, log=print):
    combos = models.grid(model_cfg)
    if quick:
        combos = combos[:1]
    rows, best = [], None
    for params in combos:
        t0 = time.perf_counter()
        m = models.build(name, model_cfg, params, seed, n_classes)
        models.fit(name, m, model_cfg, X_tr, y_tr, X_va, y_va)
        fit_s = time.perf_counter() - t0
        score = f1_score(y_va, m.predict(X_va), average="macro", zero_division=0)
        row = {**{k: v for k, v in params.items() if k != "_"}, "val_f1_macro": float(score), "fit_seconds": round(fit_s, 2)}
        if name == "lightgbm" and getattr(m, "best_iteration_", None):
            row["best_iteration"] = int(m.best_iteration_)
        rows.append(row)
        log(f"    {name} {row}")
        if best is None or score > best[0]:
            best = (score, params, m, fit_s)
    return best, rows
