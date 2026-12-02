import inspect

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import ParameterGrid
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
import lightgbm as lgb

SCALED = {"logreg"}


def grid(model_cfg):
    return list(ParameterGrid(model_cfg.get("grid", {}) or {"_": [None]}))


def build(name, model_cfg, params, seed, n_classes):
    p = {k: v for k, v in params.items() if k != "_"}
    if name == "logreg":
        return LogisticRegression(
            C=p.get("C", 1.0),
            class_weight=model_cfg.get("class_weight"),
            max_iter=model_cfg.get("max_iter", 1000),
            random_state=seed,
        )
    if name == "dtree":
        return DecisionTreeClassifier(class_weight=model_cfg.get("class_weight"), random_state=seed, **p)
    if name == "rf":
        return RandomForestClassifier(
            class_weight=model_cfg.get("class_weight"),
            n_jobs=model_cfg.get("n_jobs", -1),
            random_state=seed,
            **p,
        )
    if name == "lightgbm":
        return lgb.LGBMClassifier(
            class_weight=model_cfg.get("class_weight"),
            objective="binary" if n_classes == 2 else "multiclass",
            random_state=seed,
            n_jobs=model_cfg.get("n_jobs", -1),
            verbose=-1,
            **p,
        )
    raise ValueError(name)


def fit(name, model, model_cfg, X_tr, y_tr, X_va, y_va):
    if name == "lightgbm" and model_cfg.get("early_stopping_rounds"):
        cb = [lgb.early_stopping(model_cfg["early_stopping_rounds"], verbose=False)]
        if "eval_X" in inspect.signature(model.fit).parameters:
            model.fit(X_tr, y_tr, eval_X=(X_va,), eval_y=(y_va,), callbacks=cb)
        else:
            model.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], callbacks=cb)
    else:
        model.fit(X_tr, y_tr)
    return model
