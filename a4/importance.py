import numpy as np
import pandas as pd


def table(name, model, features):
    if name == "lightgbm":
        booster = model.booster_
        gain = booster.feature_importance(importance_type="gain")
        split = booster.feature_importance(importance_type="split")
        df = pd.DataFrame({"feature": features, "importance": gain, "split_count": split, "kind": "gain"})
    elif name in ("rf", "dtree"):
        df = pd.DataFrame({"feature": features, "importance": model.feature_importances_, "kind": "impurity"})
    elif name == "logreg":
        coef = np.abs(np.atleast_2d(model.coef_)).mean(axis=0)
        df = pd.DataFrame({"feature": features, "importance": coef, "kind": "mean_abs_coef_scaled"})
    else:
        return None
    total = df["importance"].sum()
    df["share"] = df["importance"] / total if total > 0 else 0.0
    df = df.sort_values("importance", ascending=False).reset_index(drop=True)
    df["rank"] = np.arange(1, len(df) + 1)
    return df
