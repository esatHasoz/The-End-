import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from a4.plots import GRID, INK, INK2, MODEL_LABELS, MODEL_ORDER, style

from .aggregate import METHOD_ORDER
from .common import load_json

METHOD_LABELS = {"model": "Modelin kendi önemi", "shap": "SHAP", "permutation": "Permutation",
                 "lime_disc": "LIME (dilimli)", "lime_cont": "LIME (sürekli)"}
METHOD_COLORS = {"model": "#9aa5b1", "shap": "#257de0", "permutation": "#00b894", "lime_disc": "#f47230",
                 "lime_cont": "#8a5cd1"}
TASK_TITLE = {"binary": "Saldırı mı? (binary)", "multiclass": "Hangi saldırı? (multiclass)"}
RED = "#d63031"


def order_key(df):
    return df.assign(_m=df["model"].map(lambda m: MODEL_ORDER.index(m) if m in MODEL_ORDER else 9)) \
        .sort_values(["dataset", "_m"]).drop(columns="_m")


def methods_in(df, prefix):
    return [m for m in METHOD_ORDER if f"{prefix}{m}" in df.columns and df[f"{prefix}{m}"].notna().any()]


def save(fig, path, made):
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    made.append(path.name)


def fig_cue(cue, cfg, out, made, notes):
    if cue.empty:
        notes.append("Sahte ipuçlu koşu yok, ipucu sırası grafiği çizilmedi.")
        return
    det = cfg["cue_detect_rank"]
    for task, g in cue.groupby("task"):
        g = order_key(g)
        ms = methods_in(g, "rank_")
        M = g[[f"rank_{m}" for m in ms]].to_numpy(dtype=float)
        fig, ax = plt.subplots(figsize=(1.5 * len(ms) + 4.5, 0.42 * len(g) + 2.2))
        colors = np.where(np.isnan(M), 0.5, np.where(M <= det, 1.0, 0.0))
        ax.imshow(colors, cmap=matplotlib.colors.ListedColormap(["#fbe3e1", "#f4f4f4", "#dff3e8"]), vmin=0, vmax=1,
                  aspect="auto")
        for i in range(M.shape[0]):
            for k in range(M.shape[1]):
                v = M[i, k]
                ax.text(k, i, "–" if np.isnan(v) else f"{int(v)}", ha="center", va="center", fontsize=9,
                        color=INK if np.isnan(v) or v <= det else RED, fontweight="bold" if not np.isnan(v) and v <= det else None)
        labels = []
        for r in g.itertuples():
            u = getattr(r, "cue_status", None) or {True: "kullanıyor", False: "kullanmıyor"}.get(r.uses_cue, "?")
            labels.append(f"{r.dataset} · {MODEL_LABELS.get(r.model, r.model)}  [{u}]")
        ax.set_yticks(range(len(g)))
        ax.set_yticklabels(labels, fontsize=8.5)
        ax.set_xticks(range(len(ms)))
        ax.set_xticklabels([METHOD_LABELS[m] for m in ms], fontsize=9)
        ax.xaxis.tick_top()
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0, colors=INK2)
        ax.set_title(f"Sahte ipucunun önem sırası · {TASK_TITLE.get(task, task)}\n"
                     f"yeşil: ilk {det} içinde (buldu), kırmızı: bulamadı · [model ipucunu A4 testine göre kullanıyor mu]",
                     loc="left", fontsize=10, color=INK, pad=30)
        save(fig, out / f"cue_rank_{task}.png", made)


def fig_reliability(rel, out, made):
    if rel.empty:
        return
    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = np.arange(len(rel))
    w = 0.38
    a = ax.bar(x - w / 2, rel["recall_when_used"].fillna(0), w, color="#257de0", label="Model kullanırken buldu (recall)")
    b = ax.bar(x + w / 2, rel["false_alarm_when_unused"].fillna(0), w, color="#f47230",
               label="Model kullanmazken yine üstte gösterdi")
    for bars, col in ((a, "recall_when_used"), (b, "false_alarm_when_unused")):
        for bar, v, r in zip(bars, rel[col], rel.itertuples()):
            n = (r.TP + r.FN) if col == "recall_when_used" else (r.FP + r.TN)
            ax.annotate("yok" if pd.isna(v) else f"{v:.2f}\n(n={n})", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7.5, color=INK2)
    ax.set_xticks(x)
    ax.set_xticklabels([METHOD_LABELS.get(m, m) for m in rel["method"]], fontsize=9)
    ax.set_ylim(0, 1.25)
    style(ax)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=8.5)
    ax.set_title("Açıklama yöntemlerinin sahte ipucu testi", loc="left", fontsize=11, color=INK, pad=24)
    save(fig, out / "explainer_reliability.png", made)


def grouped_rows(summ, task, cols, labels, colors, title, xlabel, path, made, xlim=None, ref=None):
    g = order_key(summ[(summ["task"] == task)])
    g = g[g[cols].notna().any(axis=1)]
    if g.empty:
        return False
    y = np.arange(len(g))[::-1]
    h = 0.8 / len(cols)
    fig, ax = plt.subplots(figsize=(9.5, 0.26 * len(g) * len(cols) + 1.8))
    for k, c in enumerate(cols):
        vals = g[c].to_numpy(dtype=float)
        pos = y + (len(cols) / 2 - k - 0.5) * h
        ax.barh(pos, np.nan_to_num(vals), height=h * 0.9, color=colors[k], label=labels[k], zorder=2)
        for yy, v in zip(pos, vals):
            if np.isfinite(v):
                ax.annotate(f"{v:.2f}", (max(v, 0), yy), xytext=(2, 0), textcoords="offset points", va="center",
                            fontsize=6.5, color=INK2)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.dataset} · {MODEL_LABELS.get(r.model, r.model)}" for r in g.itertuples()], fontsize=8.5)
    if xlim:
        ax.set_xlim(*xlim)
    if ref is not None:
        ax.axvline(ref, color=INK2, linewidth=0.8, linestyle="--")
    ax.set_xlabel(xlabel, color=INK2, fontsize=9)
    style(ax)
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=min(len(cols), 3), frameon=False, fontsize=8)
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, pad=24 + 12 * ((len(cols) - 1) // 3))
    save(fig, path, made)
    return True


def fig_faithfulness(summ, cfg, out, made, notes):
    base = summ[(summ["variant"] == "no_inject") & (summ["policy"] == "main")]
    for k in cfg["faithfulness"]["k"]:
        ms = methods_in(base, f"faith_k{k}_")
        if not ms:
            notes.append(f"k={k} için sadakat sonucu yok (feature sayısı k'dan az olabilir).")
            continue
        for task in sorted(base["task"].unique()):
            grouped_rows(base, task, [f"faith_k{k}_{m}" for m in ms], [METHOD_LABELS[m] for m in ms],
                         [METHOD_COLORS[m] for m in ms],
                         f"Sadakat (faithfulness) · {TASK_TITLE.get(task, task)} · k={k}\n"
                         f"top-{k} feature medyanla değiştirilince F1 düşüşü − rastgele {k} feature'ın düşüşü (yüksek iyi)",
                         "F1 düşüşü farkı", out / f"faithfulness_k{k}_{task}.png", made, ref=0)


def fig_stability(summ, out, made):
    base = summ[(summ["variant"] == "no_inject") & (summ["policy"] == "main")]
    ms = methods_in(base, "half_spearman_")
    cols = [f"half_spearman_{m}" for m in ms] + ["local_spearman"]
    labels = [f"{METHOD_LABELS[m]} (iki yarı)" for m in ms] + ["SHAP (küçük gürültü)"]
    colors = [METHOD_COLORS[m] for m in ms] + ["#1b4f8a"]
    for task in sorted(base["task"].unique()):
        grouped_rows(base, task, cols, labels, colors,
                     f"Kararlılık (stability) · {TASK_TITLE.get(task, task)}\n"
                     "örneklemin iki yarısındaki sıralamalar ve küçük gürültü altında satır bazında Spearman (yüksek iyi)",
                     "Spearman sıra korelasyonu", out / f"stability_{task}.png", made, xlim=(-0.2, 1.12))


def fig_agreement(agr, out, made):
    if agr.empty:
        return
    a = agr[agr["variant"] == "no_inject"]
    for task, g in a.groupby("task"):
        ms = [m for m in METHOD_ORDER if m in set(g["a"]) | set(g["b"])]
        n = len(ms)
        S = np.full((n, n), np.nan)
        O = np.full((n, n), np.nan)
        for (x, y), gg in g.groupby(["a", "b"]):
            i, j = ms.index(x), ms.index(y)
            S[i, j] = S[j, i] = gg["spearman"].mean()
            O[i, j] = O[j, i] = gg["top10_overlap"].mean()
        np.fill_diagonal(S, 1)
        np.fill_diagonal(O, 1)
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
        for ax, M, t in ((axes[0], S, "Spearman"), (axes[1], O, "Top-10 örtüşme")):
            ax.imshow(M, cmap="Blues", vmin=0, vmax=1)
            for i in range(n):
                for j in range(n):
                    if np.isfinite(M[i, j]):
                        ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=8.5,
                                color="white" if M[i, j] > 0.6 else INK)
            ax.set_xticks(range(n))
            ax.set_yticks(range(n))
            ax.set_xticklabels([METHOD_LABELS[m] for m in ms], rotation=30, ha="right", fontsize=8.5)
            ax.set_yticklabels([METHOD_LABELS[m] for m in ms], fontsize=8.5)
            for s in ax.spines.values():
                s.set_visible(False)
            ax.tick_params(length=0, colors=INK2)
            ax.set_title(t, fontsize=10, color=INK)
        fig.suptitle(f"Yöntemler arası uyum (agreement) · {TASK_TITLE.get(task, task)} · tüm set ve modellerin ortalaması",
                     x=0.01, ha="left", fontsize=10.5, color=INK)
        save(fig, out / f"agreement_{task}.png", made)


def fig_fp_share(summ, out, made):
    base = summ[(summ["variant"] == "no_inject") & (summ["policy"] == "main")]
    ms = methods_in(base, "fp_share_")
    for task in sorted(base["task"].unique()):
        grouped_rows(base, task, [f"fp_share_{m}" for m in ms], [METHOD_LABELS[m] for m in ms],
                     [METHOD_COLORS[m] for m in ms],
                     f"Alan uyumu (domain alignment) · {TASK_TITLE.get(task, task)}\n"
                     "toplam önemin parmak izi feature'larına (port, TTL, pencere vb.) düşen payı (düşük iyi)",
                     "Parmak izi payı", out / f"fingerprint_share_{task}.png", made, xlim=(0, 1.1))


def fig_per_class(xai, res, cfg, out, made, notes, top=12):
    pref = cfg.get("per_class_plot_models", ["lightgbm", "rf"])
    for j in res:
        if j["variant"] != "no_inject" or j["policy"] != "main" or j["model"] != pref[0]:
            continue
        p = Path(j["_dir"]) / "per_class_shap.csv"
        if not p.exists():
            continue
        t = pd.read_csv(p)
        classes = list(t.groupby("class")["n"].first().sort_values(ascending=False).index)
        if len(classes) < 2:
            notes.append(f"{j['dataset']} {j['task']}: tek sınıf, sınıf bazında açıklama grafiği çizilmedi.")
            continue
        feats = list(t.groupby("feature")["share"].max().sort_values(ascending=False).head(top).index)
        M = t.pivot_table(index="class", columns="feature", values="share").reindex(index=classes, columns=feats)
        fpm = t.drop_duplicates("feature").set_index("feature")["fingerprint"].reindex(feats).fillna(False)
        fps = t[t["fingerprint"]].groupby("class")["share"].sum().reindex(classes).fillna(0)
        nn = t.groupby("class")["n"].first().reindex(classes)
        fig, ax = plt.subplots(figsize=(0.75 * len(feats) + 4.5, 0.45 * len(classes) + 2.6))
        ax.imshow(M.to_numpy(dtype=float), cmap="Blues", vmin=0, vmax=max(0.05, float(np.nanmax(M.to_numpy()))), aspect="auto")
        vmax = float(np.nanmax(M.to_numpy()))
        for i in range(len(classes)):
            for k in range(len(feats)):
                v = M.iat[i, k]
                if np.isfinite(v):
                    ax.text(k, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                            color="white" if v > 0.6 * vmax else INK)
        ax.set_yticks(range(len(classes)))
        ax.set_yticklabels([f"{c} (n={nn[c]}) · parmak izi {fps[c]:.0%}" for c in classes], fontsize=8)
        ax.set_xticks(range(len(feats)))
        ax.set_xticklabels(feats, rotation=40, ha="right", fontsize=8)
        for lab, f in zip(ax.get_xticklabels(), feats):
            if fpm[f]:
                lab.set_color(RED)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
        ax.set_title(f"{j['dataset']} · {TASK_TITLE.get(j['task'], j['task'])} · {MODEL_LABELS.get(j['model'], j['model'])} · "
                     f"sınıf bazında SHAP payı (val)\nkırmızı feature: parmak izi",
                     loc="left", fontsize=10, color=INK)
        save(fig, out / f"per_class_shap_{j['dataset']}_{j['task']}.png", made)


def fig_lime(cue, out, made, notes):
    if cue.empty or "rank_lime_disc" not in cue or cue[["rank_lime_disc", "rank_lime_cont"]].isna().all().all():
        notes.append("LIME ipucu sonucu yok, LIME ayar duyarlılığı grafiği çizilmedi.")
        return
    g = order_key(cue[cue[["rank_lime_disc", "rank_lime_cont"]].notna().any(axis=1)])
    y = np.arange(len(g))[::-1]
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(g) + 1.8))
    for r, yy in zip(g.itertuples(), y):
        a, b = r.rank_lime_disc, r.rank_lime_cont
        if pd.notna(a) and pd.notna(b):
            ax.plot([a, b], [yy, yy], color=GRID, linewidth=2, zorder=1)
        if pd.notna(a):
            ax.scatter(a, yy, color=METHOD_COLORS["lime_disc"], s=36, zorder=2)
        if pd.notna(b):
            ax.scatter(b, yy, color=METHOD_COLORS["lime_cont"], s=36, zorder=2)
        if pd.notna(r.rank_shap):
            ax.scatter(r.rank_shap, yy, color=METHOD_COLORS["shap"], s=18, marker="D", zorder=3)
    ax.scatter([], [], color=METHOD_COLORS["lime_disc"], label=METHOD_LABELS["lime_disc"])
    ax.scatter([], [], color=METHOD_COLORS["lime_cont"], label=METHOD_LABELS["lime_cont"])
    ax.scatter([], [], color=METHOD_COLORS["shap"], marker="D", label="SHAP (referans)")
    ax.set_xscale("log")
    ticks = [t for t in (1, 2, 3, 5, 10, 20, 50, 100) if t <= max(2, np.nanmax(g[["rank_lime_disc", "rank_lime_cont", "rank_shap"]].to_numpy(dtype=float)) * 1.5)]
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(t) for t in ticks])
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.dataset} · {r.task} · {MODEL_LABELS.get(r.model, r.model)}" for r in g.itertuples()], fontsize=8.5)
    ax.set_xlabel("Sahte ipucunun sırası (1 = en önemli, log ölçek)", color=INK2, fontsize=9)
    style(ax)
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=8.5)
    ax.set_title("LIME ayar duyarlılığı: aynı model, iki LIME ayarı", loc="left", fontsize=10.5, color=INK, pad=24)
    save(fig, out / "lime_sensitivity.png", made)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A5 grafikleri")
    ap.add_argument("--root", required=True)
    ap.add_argument("--config", default="a5/config.json")
    ap.add_argument("--xai")
    args = ap.parse_args(argv)
    cfg = load_json(args.config)
    xai = Path(args.xai) if args.xai else Path(args.root) / "xai"
    need = ["xai_summary.csv", "cue_table.csv", "agreement.csv", "explainer_reliability.csv"]
    if not all((xai / n).exists() for n in need):
        raise SystemExit("Önce python -m a5.aggregate çalıştır.")

    def read(n):
        try:
            return pd.read_csv(xai / n)
        except pd.errors.EmptyDataError:
            return pd.DataFrame()

    summ, cue, agr, rel = (read(n) for n in need)
    from .aggregate import load_results
    res = load_results(xai)
    out = xai / "figures"
    out.mkdir(parents=True, exist_ok=True)
    made, notes = [], []
    fig_cue(cue, cfg, out, made, notes)
    fig_reliability(rel, out, made)
    fig_lime(cue, out, made, notes)
    fig_faithfulness(summ, cfg, out, made, notes)
    fig_stability(summ, out, made)
    fig_agreement(agr, out, made)
    fig_fp_share(summ, out, made)
    fig_per_class(xai, res, cfg, out, made, notes)
    lines = ["# A5 grafikleri", "", "## Çizilenler", ""] + [f"- `{m}`" for m in made]
    lines += ["", "## Çizilmeyenler ve notlar", ""] + ([f"- {n}" for n in notes] or ["- yok"])
    (out / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(made)} grafik -> {out}")
    for n in notes:
        print(f"  NOT: {n}")


if __name__ == "__main__":
    main()
