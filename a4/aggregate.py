import argparse
import json
from pathlib import Path

import pandas as pd

COLS = ["dataset", "task", "variant", "policy", "model", "heldout_evaluable", "f1_macro", "balanced_accuracy", "mcc",
        "precision_macro", "recall_macro", "fpr", "detection_recall", "recall_at_fpr_0.01", "recall_at_fpr_0.001",
        "pr_auc_attack", "roc_auc_attack", "n", "n_benign", "n_attack", "n_classes_eval",
        "within_f1_macro", "within_mcc", "within_fpr", "within_n", "within_n_classes_eval",
        "all_f1_macro", "all_mcc", "all_fpr", "all_n",
        "inj_spurious_rank", "val_f1_macro", "n_train", "n_features", "n_classes"]


def collect(root):
    rows = []
    for p in Path(root).glob("*/*/*/metrics.json"):
        m = json.loads(p.read_text(encoding="utf-8"))
        m = {k: v for k, v in m.items() if not isinstance(v, (list, dict))}
        rt = p.with_name("runtime.json")
        if rt.exists():
            m.update(json.loads(rt.read_text(encoding="utf-8")))
        rows.append(m)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    cols = [c for c in COLS if c in df.columns] + [c for c in ["tune_seconds", "best_fit_seconds"] if c in df.columns]
    return df[cols].sort_values([c for c in ["dataset", "policy", "task", "variant", "model"] if c in df.columns]).reset_index(drop=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results/baseline")
    args = ap.parse_args(argv)
    df = collect(args.root)
    if df.empty:
        print("sonuç yok")
        return
    root = Path(args.root)
    df.to_csv(root / "baseline_summary.csv", index=False)
    show = df.copy()
    for c in show.select_dtypes("number").columns:
        if c not in ("n_train", "n_features", "n_classes", "inj_spurious_rank", "n", "n_benign", "n_attack",
                     "within_n", "all_n", "n_classes_eval", "within_n_classes_eval"):
            show[c] = show[c].round(4)
    (root / "baseline_summary.md").write_text(show.to_markdown(index=False), encoding="utf-8")
    print(show.to_string(index=False))


if __name__ == "__main__":
    main()
