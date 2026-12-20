import time
import warnings

import numpy as np

from a4 import importance as a4importance

from .common import macro_f1

TREE_SHAP = {"dtree", "rf", "iforest"}
KERNEL_SHAP = {"mlp"}
SLOW_SHAP = TREE_SHAP | KERNEL_SHAP
KERNEL_SETTINGS = {"nsamples": "auto"}


def model_importance(name, model, features):
    t = a4importance.table(name, model, features)
    if t is None:
        return None
    imp = t.set_index("feature")["importance"].reindex(features).fillna(0.0)
    return imp.to_numpy(dtype=float)


def _std(vals, binary):
    if isinstance(vals, list):
        vals = np.stack(vals, axis=-1)
    vals = np.asarray(vals, dtype=np.float32)
    if vals.ndim == 2:
        vals = vals[:, :, None]
    if binary and vals.shape[2] == 2:
        vals = vals[:, :, 1:2]
    return vals


def ebm_contributions(model, A):
    F = A.shape[1]
    c = np.asarray(model.eval_terms(A), dtype=np.float32)
    if c.ndim == 2:
        c = c[:, :, None]
    phi = np.zeros((len(A), F, c.shape[2]), dtype=np.float32)
    for t, term in enumerate(model.term_features_):
        for f in term:
            phi[:, f, :] += c[:, t, :] / len(term)
    return phi


def shap_values(name, model, A, binary, background=None):
    F = A.shape[1]
    if name == "lightgbm":
        c = np.asarray(model.booster_.predict(A, pred_contrib=True), dtype=np.float32)
        if c.shape[1] == F + 1:
            return c[:, :F, None]
        K = c.shape[1] // (F + 1)
        return c.reshape(len(A), K, F + 1)[:, :, :F].transpose(0, 2, 1).copy()
    if name == "logreg":
        coef = np.atleast_2d(model.coef_).astype(np.float32)
        if coef.shape[0] == 1:
            return (A * coef[0])[:, :, None]
        return A[:, :, None] * coef.T[None, :, :]
    if name == "ebm":
        return ebm_contributions(model, A)
    if name in SLOW_SHAP:
        return shap_budget(name, model, A, binary, None, background=background)[0]
    raise ValueError(name)


def _explainer(name, model, background):
    import shap
    if name == "iforest":
        return shap.TreeExplainer(model.iforest_), {"check_additivity": False}
    if name in TREE_SHAP:
        return shap.TreeExplainer(model), {"check_additivity": False}
    if name in KERNEL_SHAP:
        if background is None:
            raise ValueError(f"{name}: Kernel SHAP için background gerekli")
        return (shap.KernelExplainer(model.predict_proba, np.asarray(background, dtype=np.float64)),
                {"nsamples": KERNEL_SETTINGS.get("nsamples", "auto"), "silent": True})
    raise ValueError(name)


def shap_budget(name, model, A, binary, budget_s, batch=20, background=None):
    if name not in SLOW_SHAP:
        return shap_values(name, model, A, binary), len(A)
    t0 = time.perf_counter()
    parts = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ex, kw = _explainer(name, model, background)
        for i in range(0, len(A), batch):
            if name in KERNEL_SHAP:
                np.random.seed(i)
            parts.append(_std(ex.shap_values(A[i:i + batch], **kw), binary))
            if budget_s is not None and time.perf_counter() - t0 > budget_s:
                break
    phi = np.concatenate(parts, axis=0)
    return phi, len(phi)


def output_index(binary, cls):
    return 0 if binary else int(cls)


def shap_global(phi):
    return np.abs(phi).mean(axis=0).mean(axis=1).astype(float)


def shap_rows(phi, rows, out_idx):
    return np.abs(phi[rows, :, out_idx]).mean(axis=0).astype(float)


def permutation(model, A, y, n_repeats, rng):
    base = macro_f1(y, model.predict(A))
    W = A.copy()
    imp = np.zeros(A.shape[1])
    for j in range(A.shape[1]):
        col = A[:, j].copy()
        drops = []
        for _ in range(n_repeats):
            W[:, j] = col[rng.permutation(len(col))]
            drops.append(base - macro_f1(y, model.predict(W)))
        W[:, j] = col
        imp[j] = float(np.mean(drops))
    return imp, base


def lime_weights(model, A, rows, labels, background, features, class_names, discretize, num_samples, seed):
    from lime.lime_tabular import LimeTabularExplainer
    F = A.shape[1]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ex = LimeTabularExplainer(background, feature_names=list(features), class_names=list(class_names),
                                  discretize_continuous=discretize, discretizer="quartile",
                                  mode="classification", random_state=seed)

        def fn(x):
            return model.predict_proba(np.asarray(x, dtype=np.float32))

        W = np.zeros((len(rows), F))
        for i, (r, lab) in enumerate(zip(rows, labels)):
            e = ex.explain_instance(A[r], fn, labels=(int(lab),), num_features=F, num_samples=num_samples)
            for j, w in e.as_map()[int(lab)]:
                W[i, j] = w
    return W
