import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .plots import GRID, INK, INK2, MODEL_LABELS, MODEL_ORDER, VARIANT_COLORS, VARIANT_LABELS, style

TASK_TITLE = {"binary": "Saldırı mı? (binary)", "multiclass": "Hangi saldırı? (multiclass)"}
VIEW_TITLE = {"heldout": "held-out test", "within": "within-episode test"}


def load_runs(root):
    rows = []
    for p in Path(root).glob("*/*/*/metrics.json"):
        m = json.loads(p.read_text(encoding="utf-8"))
        m["run_dir"] = str(p.parent)
        rows.append(m)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    for c in ("policy",):
        if c not in df.columns:
            df[c] = "main"
    return df


def within_ok(r):
    return bool((r.get("within_n_attack") or 0) > 0 and (r.get("within_n_benign") or 0) > 0)


def wilson(k, n, z=1.96):
    if not n:
        return np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def models_in(df):
    return [m for m in MODEL_ORDER if m in set(df["model"])]


def fig_class_heatmap(runs, out, notes, view):
    paths = []
    d = runs[(runs["task"] == "multiclass") & (runs["policy"] == "main")]
    for ds, g in d.groupby("dataset"):
        variants = [v for v in VARIANT_COLORS if v in set(g["variant"])]
        tables = {}
        for r in g.itertuples():
            p = Path(r.run_dir) / f"per_class_{view}.csv"
            if p.exists():
                pc = pd.read_csv(p)
                tables[(r.model, r.variant)] = pc[pc["support"] > 0].set_index("class")
        if not tables:
            notes.append(f"{ds}: {view} için per_class dosyası yok, sınıf ısı haritası çizilmedi.")
            continue
        support = pd.concat([t["support"] for t in tables.values()], axis=1).max(axis=1)
        if len(support) < 2:
            notes.append(f"{ds}: {view} görünümünde tek sınıf var ({', '.join(support.index)}), sınıf ısı haritası çizilmedi.")
            continue
        classes = support.sort_values(ascending=False).index.tolist()
        models = models_in(g)
        fig, axes = plt.subplots(1, len(models), figsize=(3.2 * len(models) + 2.5, 0.42 * len(classes) + 2.2),
                                 sharey=True, squeeze=False)
        for ax, model in zip(axes[0], models):
            mat = np.full((len(classes), len(variants)), np.nan)
            for j, v in enumerate(variants):
                t = tables.get((model, v))
                if t is not None:
                    mat[:, j] = [t["f1"].get(c, np.nan) for c in classes]
            ax.imshow(mat, cmap="Blues", vmin=0, vmax=1, aspect="auto")
            for i in range(len(classes)):
                for j in range(len(variants)):
                    v = mat[i, j]
                    if np.isfinite(v):
                        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.5,
                                color="white" if v > 0.6 else INK)
            ax.set_xticks(range(len(variants)))
            ax.set_xticklabels([VARIANT_LABELS[v] for v in variants], rotation=35, ha="right", fontsize=8)
            ax.set_title(MODEL_LABELS.get(model, model), fontsize=9, color=INK)
            ax.tick_params(length=0, colors=INK2)
            for s in ax.spines.values():
                s.set_visible(False)
        axes[0][0].set_yticks(range(len(classes)))
        axes[0][0].set_yticklabels([f"{c} (n={int(support[c]):,})" for c in classes], fontsize=8)
        fig.suptitle(f"{ds} · sınıf bazında F1 · multiclass · {VIEW_TITLE[view]}", x=0.01, ha="left",
                     fontsize=11, color=INK, fontweight="bold")
        fig.tight_layout(rect=(0, 0, 1, 0.94))
        p = out / f"class_heatmap_{ds}_{view}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def fig_old_vs_new(runs, old, out, notes):
    if old is None:
        notes.append("Eski (v2) baseline_summary.csv verilmedi (--old), eski/yeni bölme karşılaştırması çizilmedi.")
        return []
    if "policy" not in old.columns:
        old = old.assign(policy="main")
    paths = []
    new = runs[(runs["variant"] == "no_inject") & (runs["policy"] == "main")]
    ref = old[(old["variant"] == "no_inject") & (old["policy"] == "main")].set_index(["dataset", "task", "model"])["f1_macro"]
    for task, g in new.groupby("task"):
        rows = []
        for r in g.itertuples():
            rr = r._asdict()
            rows.append({
                "label": f"{r.dataset} · {MODEL_LABELS.get(r.model, r.model)}",
                "order": (r.dataset, MODEL_ORDER.index(r.model) if r.model in MODEL_ORDER else 9),
                "old": ref.get((r.dataset, task, r.model), np.nan),
                "heldout": rr.get("f1_macro") if rr.get("heldout_evaluable") else np.nan,
                "within": rr.get("within_f1_macro") if within_ok(rr) else np.nan,
            })
        t = pd.DataFrame(rows).sort_values("order")
        t = t[t[["old", "heldout", "within"]].notna().any(axis=1)]
        if t.empty or t["old"].isna().all():
            notes.append(f"{task}: eski sonuçlarda bu setler yok, eski/yeni karşılaştırması çizilmedi.")
            continue
        series = [("old", "Eski bölme (v2, aynı oturum)", "#9aa5b1"),
                  ("within", "Yeni, within-episode", "#f47230"),
                  ("heldout", "Yeni, held-out (dürüst)", "#257de0")]
        y = np.arange(len(t))[::-1]
        h = 0.26
        fig, ax = plt.subplots(figsize=(10, 0.55 * len(t) + 1.8))
        for k, (col, lab, color) in enumerate(series):
            vals = t[col].to_numpy(dtype=float)
            pos = y + (1 - k) * h
            ax.barh(pos, np.nan_to_num(vals), height=h * 0.92, color=color, label=lab, zorder=2)
            for yy, v in zip(pos, vals):
                ax.annotate("yok" if not np.isfinite(v) else f"{v:.2f}", (0 if not np.isfinite(v) else v, yy),
                            xytext=(3, 0), textcoords="offset points", va="center", fontsize=7, color=INK2)
        ax.set_yticks(y)
        ax.set_yticklabels(t["label"], fontsize=8.5)
        ax.set_xlim(0, 1.1)
        ax.set_xlabel("Test macro-F1 (normal model)", color=INK2, fontsize=9)
        style(ax)
        ax.yaxis.grid(False)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=8.5)
        ax.set_title(f"Eski ve yeni bölme · {TASK_TITLE[task]}\n'yok': o görünümde saldırı ya da benign yok",
                     loc="left", fontsize=11, color=INK, pad=26)
        fig.tight_layout()
        p = out / f"old_vs_new_{task}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def fig_fpr_ci(runs, out, notes):
    paths = []
    d = runs[(runs["policy"] == "main") & (runs["task"] == "binary")]
    for ds, g in d.groupby("dataset"):
        variants = [v for v in VARIANT_COLORS if v in set(g["variant"])]
        nb = g["n_benign"].dropna()
        if nb.empty or nb.max() == 0:
            notes.append(f"{ds}: held-out'ta benign yok, FPR grafiği çizilmedi.")
            continue
        models = models_in(g)
        x = np.arange(len(models))
        w = 0.8 / max(len(variants), 1)
        fig, ax = plt.subplots(figsize=(9, 4.2))
        for i, v in enumerate(variants):
            vals, lo, hi = [], [], []
            for m in models:
                r = g[(g["model"] == m) & (g["variant"] == v)]
                if r.empty or pd.isna(r["fpr"].iloc[0]):
                    vals.append(np.nan); lo.append(0); hi.append(0)
                    continue
                f, n = float(r["fpr"].iloc[0]), int(r["n_benign"].iloc[0])
                a, b = wilson(round(f * n), n)
                vals.append(f); lo.append(f - a); hi.append(b - f)
            pos = x + (i - (len(variants) - 1) / 2) * w
            ax.bar(pos, vals, w * 0.92, color=VARIANT_COLORS[v], label=VARIANT_LABELS[v], zorder=2,
                   yerr=[lo, hi], error_kw={"elinewidth": 0.9, "capsize": 2, "ecolor": INK2})
            for xx, vv in zip(pos, vals):
                if np.isfinite(vv):
                    ax.annotate(f"{vv:.1%}", (xx, vv), xytext=(0, 3), textcoords="offset points", ha="center",
                                fontsize=7, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels([MODEL_LABELS.get(m, m) for m in models])
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=1))
        style(ax)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(variants), frameon=False, fontsize=8.5)
        n = int(nb.max())
        warn = " · az satır, farklar gürültü olabilir" if n < 1000 else ""
        ax.set_title(f"{ds} · benign'e yanlış alarm (FPR), binary, held-out · benign n={n:,}{warn}\n"
                     f"çizgiler: %95 güven aralığı (Wilson)", loc="left", fontsize=10, color=INK, pad=26)
        fig.tight_layout()
        p = out / f"fpr_ci_{ds}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def fig_injection_fpr(runs, out, notes):
    base = runs[(runs["variant"] == "no_inject") & (runs["policy"] == "main")].set_index(["dataset", "task", "model"])
    d = runs[(runs["variant"] == "with_inj_spurious") & (runs["policy"] == "main")].copy()
    if d.empty:
        notes.append("Sahte ipuçlu koşu yok, sahte ipucu + FPR grafiği çizilmedi.")
        return []
    d["_m"] = d["model"].map({m: i for i, m in enumerate(MODEL_ORDER)})
    d = d.sort_values(["dataset", "task", "_m"])
    rows = []
    for r in d.itertuples():
        key = (r.dataset, r.task, r.model)
        b = base.loc[key] if key in base.index else None
        rows.append({
            "label": f"{r.dataset} · {r.task} · {MODEL_LABELS.get(r.model, r.model)}",
            "f1_ref": b["f1_macro"] if b is not None else np.nan, "f1_inj": r.f1_macro,
            "fpr_ref": b["fpr"] if b is not None else np.nan, "fpr_inj": r.fpr,
            "rank": getattr(r, "inj_spurious_rank", np.nan),
        })
    t = pd.DataFrame(rows)
    t = t[t[["f1_ref", "f1_inj", "fpr_ref", "fpr_inj"]].notna().any(axis=1)]
    if t.empty:
        notes.append("Held-out görünümünde sahte ipucu karşılaştırması yapılabilecek koşu yok.")
        return []
    y = np.arange(len(t))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(13, 0.4 * len(t) + 1.9), sharey=True)
    for ax, (a, b, title, pct) in zip(axes, [("f1_ref", "f1_inj", "Macro-F1 (yüksek iyi)", False),
                                             ("fpr_ref", "fpr_inj", "Benign'e yanlış alarm, FPR (düşük iyi)", True)]):
        for yy, r in zip(y, t.itertuples()):
            ax.plot([getattr(r, a), getattr(r, b)], [yy, yy], color=GRID, linewidth=2, zorder=1)
        ax.scatter(t[a], y, s=50, color="#257de0", edgecolor="white", linewidth=1.5, zorder=3, label="Normal model")
        ax.scatter(t[b], y, s=50, color="#f47230", edgecolor="white", linewidth=1.5, zorder=3, label="Sahte ipuçlu model")
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        style(ax)
        ax.yaxis.grid(False)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        if pct:
            ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=1))
    for yy, r in zip(y, t.itertuples()):
        if pd.notna(r.rank):
            axes[1].annotate(f"sıra {int(r.rank)}", (1.01, yy), xycoords=("axes fraction", "data"), va="center",
                             fontsize=8, color=INK if r.rank == 1 else INK2)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(t["label"], fontsize=8)
    axes[0].legend(loc="lower left", bbox_to_anchor=(0, 1.06), ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Sahte ipucu testi · held-out · F1 ve yanlış alarm birlikte (sağda: sahte ipucunun önem sırası)",
                 x=0.01, ha="left", fontsize=11, color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 0.97, 0.95))
    p = out / "injection_f1_fpr.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    return [p]


def fig_single_feature(diag, cfg, out, notes, top=15):
    paths = []
    if not diag.exists():
        notes.append(f"{diag} yok, tek feature grafiği çizilmedi (önce a4.diagnose).")
        return paths
    for p in sorted(diag.glob("*_single_feature.csv")):
        ds = p.name[: -len("_single_feature.csv")]
        sf = pd.read_csv(p)
        cols = [c for c in ("heldout_f1", "within_f1") if c in sf.columns and sf[c].notna().any()]
        if not cols:
            notes.append(f"{ds}: tek feature sonuçlarında değer yok.")
            continue
        key = cols[0]
        sf = sf.sort_values(key, ascending=False).head(top).iloc[::-1]
        dcfg = cfg.get("datasets", {}).get(ds, {})
        fp = set(dcfg.get("fingerprint_features", []))
        sc = set(dcfg.get("shortcut_features", [])) - fp
        y = np.arange(len(sf))
        h = 0.8 / len(cols)
        fig, ax = plt.subplots(figsize=(9, 0.38 * len(sf) + 1.8))
        colors = {"heldout_f1": "#257de0", "within_f1": "#f47230"}
        labels = {"heldout_f1": "Held-out", "within_f1": "Within-episode"}
        for k, c in enumerate(cols):
            pos = y + (k - (len(cols) - 1) / 2) * h
            ax.barh(pos, sf[c].fillna(0), height=h * 0.9, color=colors[c], label=labels[c], zorder=2)
            for yy, v in zip(pos, sf[c]):
                if pd.notna(v):
                    ax.annotate(f"{v:.2f}", (v, yy), xytext=(3, 0), textcoords="offset points", va="center",
                                fontsize=7, color=INK2)
        ax.axvline(0.9, color="#c0392b", linewidth=1, linestyle="--", zorder=1)
        ax.set_yticks(y)
        ticks = [f"{f}  [ortam izi]" if f in fp else f"{f}  [shortcut adayı]" if f in sc else f for f in sf["feature"]]
        ax.set_yticklabels(ticks, fontsize=8.5)
        for lab, f in zip(ax.get_yticklabels(), sf["feature"]):
            if f in fp or f in sc:
                lab.set_color("#c0392b")
        ax.set_xlim(0, 1.1)
        ax.set_xlabel("Tek feature ile derinliği 3 karar ağacı, binary macro-F1", color=INK2, fontsize=9)
        style(ax)
        ax.yaxis.grid(False)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=8.5)
        ax.set_title(f"{ds} · tek başına saldırıyı ayıran feature'lar (kesikli çizgi: 0.9)",
                     loc="left", fontsize=11, color=INK, pad=24)
        fig.tight_layout()
        out_p = out / f"single_feature_{ds}.png"
        fig.savefig(out_p, dpi=150)
        plt.close(fig)
        paths.append(out_p)
    return paths


def main(argv=None):
    ap = argparse.ArgumentParser(description="Rapor grafikleri (mevcut sonuçlardan, model koşusu gerekmez)")
    ap.add_argument("--root", required=True, help="results/v3/group_x")
    ap.add_argument("--config", default="a4/config.json")
    ap.add_argument("--old", nargs="*", default=[], help="eski (v2) baseline_summary.csv dosyaları")
    ap.add_argument("--diag", help="diagnostics klasörü (varsayılan: <root>/diagnostics)")
    a = ap.parse_args(argv)
    root = Path(a.root)
    runs = load_runs(root)
    if runs.empty:
        raise SystemExit(f"{root} altında metrics.json yok.")
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8")) if Path(a.config).exists() else {}
    old = None
    old_files = [Path(p) for p in a.old if Path(p).exists()]
    if old_files:
        old = pd.concat([pd.read_csv(p) for p in old_files], ignore_index=True)
        old = old[old["dataset"].isin(set(runs["dataset"]))]
    out = root / "figures_report"
    out.mkdir(parents=True, exist_ok=True)
    notes = []
    for p in a.old:
        if not Path(p).exists():
            notes.append(f"{p} bulunamadı.")
    made = []
    made += fig_class_heatmap(runs, out, notes, "heldout")
    made += fig_class_heatmap(runs, out, notes, "within")
    made += fig_old_vs_new(runs, old, out, notes)
    made += fig_fpr_ci(runs, out, notes)
    made += fig_injection_fpr(runs, out, notes)
    made += fig_single_feature(Path(a.diag) if a.diag else root / "diagnostics", cfg, out, notes)
    lines = ["# Rapor grafikleri", "", "## Çizilenler", ""] + [f"- `{p.name}`" for p in made]
    lines += ["", "## Çizilmeyenler ve notlar", ""] + ([f"- {n}" for n in notes] or ["- yok"])
    (out / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(made)} grafik → {out}")
    for p in made:
        print(f"  {p.name}")
    for n in notes:
        print(f"  NOT: {n}")


if __name__ == "__main__":
    main()
