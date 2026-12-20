import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
VARIANT_COLORS = {"no_inject": "#257de0", "with_inj_spurious": "#f47230", "no_fingerprint": "#00b894",
                  "no_shortcut": "#8a5cd1"}
VARIANT_LABELS = {"no_inject": "Normal", "with_inj_spurious": "+ Sahte ipucu", "no_fingerprint": "− Parmak izi",
                  "no_shortcut": "− Shortcut adayları"}
VIEW_COLORS = {"heldout": "#257de0", "within": "#f47230", "all": "#9aa5b1"}
VIEW_LABELS = {"heldout": "Held-out (dürüst)", "within": "Within-episode (iyimser)", "all": "Hepsi"}
VIEW_TITLE = {"heldout": "held-out test", "within": "within-episode test", "all": "tüm test"}
POLICY_COLORS = {"main": "#257de0", "with_flagged": "#f47230"}
POLICY_LABELS = {"main": "Şüpheli etiketler çıkarılmış", "with_flagged": "Şüpheli etiketler dahil"}
MODEL_ORDER = ["logreg", "dtree", "rf", "lightgbm", "ebm", "mlp", "iforest"]
MODEL_LABELS = {"logreg": "Log. Reg.", "dtree": "Karar ağacı", "rf": "Random Forest", "lightgbm": "LightGBM",
                "ebm": "EBM", "mlp": "Sinir ağı (MLP)", "iforest": "Isolation Forest"}
METRICS = [("f1_macro", "Macro-F1 (yüksek iyi)"), ("mcc", "MCC (yüksek iyi)"), ("fpr", "Benign'e yanlış alarm, FPR (düşük iyi)")]
SEQ = "Blues"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def bar_label(ax, bars, fmt):
    for b in bars:
        h = b.get_height()
        if np.isfinite(h):
            ax.annotate(fmt(h), (b.get_x() + b.get_width() / 2, h), xytext=(0, 2), textcoords="offset points",
                        ha="center", va="bottom", fontsize=7.5, color=INK)


def grouped(ax, df, group_col, groups, colors, metric, fmt):
    models = [m for m in MODEL_ORDER if m in set(df["model"])]
    x = np.arange(len(models))
    w = 0.8 / max(len(groups), 1)
    for i, g in enumerate(groups):
        vals = [df.loc[(df["model"] == m) & (df[group_col] == g), metric].mean() for m in models]
        bars = ax.bar(x + (i - (len(groups) - 1) / 2) * w, vals, w * 0.92, color=colors[g], label=g, zorder=2)
        bar_label(ax, bars, fmt)
    ax.set_xticks(x)
    ax.set_xticklabels([MODEL_LABELS.get(m, m) for m in models])
    style(ax)


def fig_variants(df, out, view="heldout"):
    paths = []
    sub = df[df["policy"] == "main"] if "policy" in df.columns else df
    for (ds, task), d in sub.groupby(["dataset", "task"]):
        variants = [v for v in VARIANT_COLORS if v in set(d["variant"])]
        n_models = len([m for m in MODEL_ORDER if m in set(d["model"])])
        fig, axes = plt.subplots(1, 3, figsize=(15 + 2.6 * max(n_models - 4, 0), 4.2))
        for ax, (m, title) in zip(axes, METRICS):
            if m not in d.columns:
                ax.axis("off")
                continue
            fmt = (lambda v: f"{v:.1%}") if m == "fpr" else (lambda v: f"{v:.2f}")
            grouped(ax, d, "variant", variants, VARIANT_COLORS, m, fmt)
            ax.set_title(title, fontsize=10, color=INK, loc="left")
            if m != "fpr":
                ax.set_ylim(0, 1.08)
            else:
                ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
                top = np.nanmax(d[m].to_numpy(dtype=float)) if d[m].notna().any() else 0.0
                ax.set_ylim(0, max(top * 1.2, 0.01))
        handles = [plt.Rectangle((0, 0), 1, 1, color=VARIANT_COLORS[v]) for v in variants]
        fig.legend(handles, [VARIANT_LABELS[v] for v in variants], loc="upper right", ncol=len(variants), frameon=False, fontsize=9)
        fig.suptitle(f"{ds} · {'Saldırı mı? (binary)' if task == 'binary' else 'Hangi saldırı? (multiclass)'} · {VIEW_TITLE[view]}",
                     x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
        fig.tight_layout(rect=(0, 0, 1, 0.92))
        p = out / f"variants_{ds}_{task}_{view}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def fig_injection(df, out, view="heldout"):
    base = df[(df["variant"] == "no_inject") & (df["policy"] == "main")]
    d = df[(df["variant"] == "with_inj_spurious") & (df["policy"] == "main")]
    if d.empty:
        return []
    ref = base.set_index(["dataset", "task", "model"])["f1_macro"]
    rows = d.assign(_m=d["model"].map({m: i for i, m in enumerate(MODEL_ORDER)}),
                    ref=[ref.get((r.dataset, r.task, r.model), np.nan) for r in d.itertuples()])
    rows = rows[rows[["ref", "f1_macro"]].notna().any(axis=1)].sort_values(["dataset", "task", "_m"])
    if rows.empty:
        return []
    labels = [f"{r.dataset} · {r.task} · {MODEL_LABELS.get(r.model, r.model)}" for r in rows.itertuples()]
    y = np.arange(len(rows))[::-1]
    fig, ax = plt.subplots(figsize=(10, 0.38 * len(rows) + 1.6))
    for yi, r in zip(y, rows.itertuples()):
        ax.plot([r.ref, r.f1_macro], [yi, yi], color=GRID, linewidth=2, zorder=1)
    ax.scatter(rows["ref"], y, s=60, color="#257de0", edgecolor="white", linewidth=2, zorder=3,
               label="Normal model, test")
    ax.scatter(rows["f1_macro"], y, s=60, color="#f47230", edgecolor="white", linewidth=2, zorder=3,
               label="Sahte ipuçlu model, test (ipucu rastgele)")
    for yi, r in zip(y, rows.itertuples()):
        rk = getattr(r, "inj_spurious_rank", np.nan)
        if pd.notna(rk):
            ax.annotate(f"sıra {int(rk)}", (1.01, yi), xycoords=("axes fraction", "data"), va="center", fontsize=8,
                        color=INK if rk == 1 else INK2, fontweight="bold" if rk == 1 else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel(f"Macro-F1 ({VIEW_TITLE[view]})", color=INK2, fontsize=9)
    style(ax)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.yaxis.grid(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9)
    ax.set_title("Sahte ipucu testi: aynı test setinde normal model ile sahte ipuçlu model arasındaki düşüş\n"
                 "(sağda: sahte ipucunun modelin önem sıralamasındaki yeri)",
                 loc="left", fontsize=11, color=INK, pad=28)
    fig.tight_layout()
    p = out / f"injection_{view}.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    return [p]


def fig_views(raw, out):
    d = raw[(raw["variant"] == "no_inject") & (raw["policy"] == "main")]
    paths = []
    for (ds, task), g in d.groupby(["dataset", "task"]):
        long = []
        for v, col in (("heldout", "f1_macro"), ("within", "within_f1_macro"), ("all", "all_f1_macro")):
            if col in g.columns:
                long.append(g.assign(view=v, value=g[col]))
        if not long:
            continue
        lg = pd.concat(long)
        views = [v for v in VIEW_COLORS if lg.loc[lg["view"] == v, "value"].notna().any()]
        fig, ax = plt.subplots(figsize=(10, 4.6))
        grouped(ax, lg, "view", views, VIEW_COLORS, "value", lambda v: f"{v:.2f}")
        ax.set_ylim(0, 1.08)
        handles = [plt.Rectangle((0, 0), 1, 1, color=VIEW_COLORS[v]) for v in views]
        fig.legend(handles, [VIEW_LABELS[v] for v in views], loc="upper left", bbox_to_anchor=(0.01, 0.91),
                   ncol=len(views), frameon=False, fontsize=9)
        fig.suptitle(f"{ds} · {task} · macro-F1 (held-out ile within farkı = eski skorların şişme payı)",
                     x=0.01, ha="left", fontsize=11, color=INK, fontweight="bold")
        fig.tight_layout(rect=(0, 0, 1, 0.82))
        p = out / f"views_{ds}_{task}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def fig_policy(df, out, view="heldout"):
    if "policy" not in df.columns or "with_flagged" not in set(df["policy"]):
        return []
    paths = []
    for ds in sorted(set(df.loc[df["policy"] == "with_flagged", "dataset"])):
        d = df[(df["dataset"] == ds) & (df["variant"] == "no_inject")]
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for ax, task in zip(axes, ["binary", "multiclass"]):
            dt = d[d["task"] == task]
            grouped(ax, dt, "policy", ["main", "with_flagged"], POLICY_COLORS, "f1_macro", lambda v: f"{v:.2f}")
            ax.set_ylim(0, 1.08)
            ax.set_title("Saldırı mı? (binary)" if task == "binary" else "Hangi saldırı? (multiclass)", loc="left", fontsize=10, color=INK)
        handles = [plt.Rectangle((0, 0), 1, 1, color=POLICY_COLORS[k]) for k in POLICY_COLORS]
        fig.legend(handles, list(POLICY_LABELS.values()), loc="upper right", ncol=2, frameon=False, fontsize=9)
        fig.suptitle(f"{ds} · etiket gürültüsünün etkisi · test macro-F1", x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
        fig.tight_layout(rect=(0, 0, 1, 0.9))
        p = out / f"label_policy_{ds}_{view}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def fig_confusion(run_dir):
    p = run_dir / "confusion.csv"
    if not p.exists():
        return None
    cm = pd.read_csv(p, index_col=0)
    norm = cm.div(cm.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    n = len(cm)
    fig, ax = plt.subplots(figsize=(max(6.5, 1.6 + 0.62 * n), max(4.5, 1.6 + 0.55 * n)))
    ax.imshow(norm.values, cmap=SEQ, vmin=0, vmax=1)
    for i in range(n):
        for j in range(n):
            v = norm.values[i, j]
            if v >= 0.005:
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=7.5, color="white" if v > 0.55 else INK)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(cm.columns, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(cm.index, fontsize=8)
    ax.set_xlabel("Tahmin", color=INK2, fontsize=9)
    ax.set_ylabel("Gerçek sınıf", color=INK2, fontsize=9)
    ax.tick_params(length=0, colors=INK2)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.suptitle(f"{run_dir.parent.parent.name} · {run_dir.parent.name} · {MODEL_LABELS.get(run_dir.name, run_dir.name)}\n"
                 f"her satır = o sınıfın gerçek örnekleri, yüzde = nereye tahmin edildi",
                 x=0.02, ha="left", fontsize=9, color=INK)
    fig.tight_layout()
    out = run_dir / "confusion.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def fig_importance(run_dir, top=15):
    p = run_dir / "feature_importance.csv"
    if not p.exists():
        return None
    imp = pd.read_csv(p).sort_values("rank").head(top)
    fig, ax = plt.subplots(figsize=(8, 0.34 * len(imp) + 1.3))
    colors = ["#f47230" if f == "inj_spurious" else "#257de0" for f in imp["feature"]]
    y = np.arange(len(imp))[::-1]
    ax.barh(y, imp["share"], color=colors, height=0.7)
    for yi, v in zip(y, imp["share"]):
        ax.annotate(f"{v:.1%}", (v, yi), xytext=(3, 0), textcoords="offset points", va="center", fontsize=8, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(imp["feature"], fontsize=8.5)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    style(ax)
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    kind = imp["kind"].iloc[0] if "kind" in imp.columns and len(imp) else ""
    ax.set_title(f"{run_dir.parent.parent.name} · {run_dir.parent.name} · {MODEL_LABELS.get(run_dir.name, run_dir.name)}\nmodelin kendi önem payı ({kind}); turuncu = sahte ipucu",
                 loc="left", fontsize=9, color=INK)
    fig.tight_layout()
    out = run_dir / "importance.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="A4 grafikleri: özet figürler + her koşu için confusion ve importance")
    ap.add_argument("--root", default="results/baseline")
    ap.add_argument("--no-per-run", action="store_true", help="koşu bazında confusion/importance çizme")
    ap.add_argument("--view", choices=("heldout", "within", "all"), default="heldout")
    args = ap.parse_args(argv)
    root = Path(args.root)
    summary = root / "baseline_summary.csv"
    if not summary.exists():
        raise SystemExit(f"{summary} yok. Önce `python -m a4.aggregate --root {root}`.")
    raw = pd.read_csv(summary)
    if "policy" not in raw.columns:
        raw["policy"] = "main"
    df = raw.copy()
    if args.view != "heldout":
        for k in ("f1_macro", "mcc", "fpr"):
            col = f"{args.view}_{k}"
            if col in df.columns:
                df[k] = df[col]
    out = root / "figures"
    out.mkdir(parents=True, exist_ok=True)
    made = fig_variants(df, out, args.view) + fig_injection(df, out, args.view) + fig_policy(df, out, args.view)
    made += fig_views(raw, out)
    n_run = 0
    if not args.no_per_run:
        for run_dir in sorted({p.parent for p in root.glob("*/*/*/metrics.json")}):
            for f in (fig_confusion(run_dir), fig_importance(run_dir)):
                if f:
                    n_run += 1
    print(f"{len(made)} özet figür → {out}")
    for p in made:
        print(f"  {p.name}")
    print(f"{n_run} koşu figürü (her koşunun klasöründe confusion.png, importance.png)")


if __name__ == "__main__":
    main()
