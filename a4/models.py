import inspect

import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import ParameterGrid
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils.class_weight import compute_sample_weight
import lightgbm as lgb

SCALED = {"logreg", "mlp"}


def grid(model_cfg):
    return list(ParameterGrid(model_cfg.get("grid", {}) or {"_": [None]}))


class IForestDetector:

    def __init__(self, n_estimators=200, max_samples="auto", threshold_fpr=0.01, n_jobs=-1, random_state=None):
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.threshold_fpr = threshold_fpr
        self.n_jobs = n_jobs
        self.random_state = random_state
        self.classes_ = np.array([0, 1])

    def fit(self, X, y):
        X, y = np.asarray(X), np.asarray(y)
        benign = X[y == 0]
        if len(benign) < 2:
            raise ValueError("Isolation Forest için train'de en az 2 benign satır gerekli")
        ms = self.max_samples
        if isinstance(ms, (int, np.integer)) and ms > len(benign):
            ms = len(benign)
        self.iforest_ = IsolationForest(n_estimators=self.n_estimators, max_samples=ms, n_jobs=self.n_jobs,
                                        random_state=self.random_state)
        self.iforest_.fit(benign)
        self.n_benign_train_ = int(len(benign))
        s = self.score(benign)
        self.threshold_ = float(np.quantile(s, 1 - self.threshold_fpr))
        self.scale_ = self._scale(s)
        self.threshold_source_ = "train_benign"
        return self

    def set_threshold(self, X_val, y_val):
        X_val, y_val = np.asarray(X_val), np.asarray(y_val)
        s = np.sort(self.score(X_val[y_val == 0]))
        if len(s) == 0:
            return self
        k = int(np.floor((1 - self.threshold_fpr) * len(s)))
        k = min(max(k, 0), len(s) - 1)
        self.threshold_ = float(s[k])
        self.scale_ = self._scale(s)
        self.n_benign_val_ = int(len(s))
        self.threshold_source_ = "val_benign"
        return self

    @staticmethod
    def _scale(s):
        q75, q25 = np.percentile(s, [75, 25])
        sc = float(q75 - q25)
        if not np.isfinite(sc) or sc <= 0:
            sc = float(np.std(s)) or 1.0
        return sc

    def score(self, X):
        return -self.iforest_.score_samples(np.asarray(X))

    def decision_function(self, X):
        return self.score(X) - self.threshold_

    def predict(self, X):
        return (self.score(X) > self.threshold_).astype(np.int32)

    def predict_proba(self, X):
        z = np.clip((self.score(X) - self.threshold_) / self.scale_, -50, 50)
        p = 1.0 / (1.0 + np.exp(-z))
        return np.column_stack([1.0 - p, p])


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
    if name == "ebm":
        from interpret.glassbox import ExplainableBoostingClassifier
        kw = {k: model_cfg[k] for k in ("outer_bags", "max_bins", "max_rounds", "learning_rate") if k in model_cfg}
        return ExplainableBoostingClassifier(n_jobs=model_cfg.get("n_jobs", -1), random_state=seed, **kw, **p)
    if name == "mlp":
        p = dict(p)
        if "hidden_layer_sizes" in p:
            p["hidden_layer_sizes"] = tuple(p["hidden_layer_sizes"])
        return MLPClassifier(
            max_iter=model_cfg.get("max_iter", 200),
            early_stopping=model_cfg.get("early_stopping", True),
            batch_size=model_cfg.get("batch_size", 512),
            random_state=seed,
            **p,
        )
    if name == "iforest":
        if n_classes != 2:
            raise ValueError("iforest sadece binary görevde kullanılır")
        return IForestDetector(threshold_fpr=model_cfg.get("threshold_fpr", 0.01), n_jobs=model_cfg.get("n_jobs", -1),
                               random_state=seed, **p)
    raise ValueError(name)


def clip_weights(w, ratio):
    w = np.asarray(w, dtype=float)
    if ratio is None or w.max() <= ratio * w.mean():
        return w / w.mean()
    cap = ratio * w.mean()
    for _ in range(200):
        new = ratio * np.minimum(w, cap).mean()
        if abs(new - cap) <= 1e-12 * cap:
            break
        cap = new
    w = np.minimum(w, cap)
    return w / w.mean()


def _balanced_weights(model_cfg, y):
    if model_cfg.get("class_weight") == "balanced":
        return clip_weights(compute_sample_weight("balanced", y), model_cfg.get("max_weight_ratio"))
    return None


def fit(name, model, model_cfg, X_tr, y_tr, X_va, y_va):
    if name == "lightgbm" and model_cfg.get("early_stopping_rounds"):
        cb = [lgb.early_stopping(model_cfg["early_stopping_rounds"], verbose=False)]
        if "eval_X" in inspect.signature(model.fit).parameters:
            model.fit(X_tr, y_tr, eval_X=(X_va,), eval_y=(y_va,), callbacks=cb)
        else:
            model.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], callbacks=cb)
    elif name in ("ebm", "mlp"):
        w = _balanced_weights(model_cfg, y_tr)
        if w is not None and "sample_weight" not in inspect.signature(model.fit).parameters:
            import sklearn
            raise RuntimeError(f"{name}: bu scikit-learn sürümü ({sklearn.__version__}) sample_weight desteklemiyor; "
                               "scikit-learn>=1.7 gerekli (pip install -r requirements.txt)")
        model.fit(X_tr, y_tr, sample_weight=w)
    elif name == "iforest":
        model.fit(X_tr, y_tr)
        model.set_threshold(X_va, y_va)
    else:
        model.fit(X_tr, y_tr)
    return model
