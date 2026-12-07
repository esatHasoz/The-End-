import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_recall_fscore_support,
    precision_score,
    recall_score,
    roc_auc_score,
)


def attack_score(proba, benign_index):
    if proba.shape[1] == 2 and benign_index == 0:
        return proba[:, 1]
    return 1.0 - proba[:, benign_index]


def thresholds_at_fpr(score_val, is_attack_val, fprs):
    benign = np.sort(score_val[~is_attack_val])
    out = {}
    for f in fprs:
        if len(benign) == 0:
            out[f] = None
            continue
        k = int(np.floor((1 - f) * len(benign)))
        k = min(max(k, 0), len(benign) - 1)
        out[f] = float(benign[k])
    return out


def detection_at_threshold(score, is_attack, thr):
    if thr is None:
        return None, None
    flag = score > thr
    rec = float(flag[is_attack].mean()) if is_attack.any() else None
    fpr = float(flag[~is_attack].mean()) if (~is_attack).any() else None
    return rec, fpr


def evaluate(y_true, y_pred, proba, classes, benign_index, val_score=None, val_is_attack=None, fprs=(0.01, 0.001)):
    all_labels = list(range(len(classes)))
    labels = sorted(set(np.asarray(y_true).tolist()))
    m = {
        "n": int(len(y_true)),
        "classes_eval": [classes[i] for i in labels],
        "n_classes_eval": len(labels),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "precision_macro": float(precision_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
        "mcc": float(matthews_corrcoef(y_true, y_pred)),
    }
    m["evaluable"] = bool(len(labels) >= 2)
    if benign_index is not None:
        is_attack = y_true != benign_index
        m["n_benign"] = int((~is_attack).sum())
        m["n_attack"] = int(is_attack.sum())
        pred_attack = y_pred != benign_index
        m["fpr"] = float(pred_attack[~is_attack].mean()) if (~is_attack).any() else None
        m["detection_recall"] = float(pred_attack[is_attack].mean()) if is_attack.any() else None
        if proba is not None:
            s = attack_score(proba, benign_index)
            if is_attack.any() and (~is_attack).any():
                m["roc_auc_attack"] = float(roc_auc_score(is_attack, s))
                m["pr_auc_attack"] = float(average_precision_score(is_attack, s))
            if val_score is not None:
                thr = thresholds_at_fpr(val_score, val_is_attack, fprs)
                for f in fprs:
                    rec, achieved = detection_at_threshold(s, is_attack, thr[f])
                    m[f"recall_at_fpr_{f}"] = rec
                    m[f"test_fpr_at_val_thr_{f}"] = achieved
                    m[f"thr_{f}"] = thr[f]
    p, r, f1, sup = precision_recall_fscore_support(y_true, y_pred, labels=all_labels, zero_division=0)
    per_class = pd.DataFrame({"class": classes, "precision": p, "recall": r, "f1": f1, "support": sup})
    cm = pd.DataFrame(confusion_matrix(y_true, y_pred, labels=all_labels), index=classes, columns=classes)
    return m, per_class, cm
