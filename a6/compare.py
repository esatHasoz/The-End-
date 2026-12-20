import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from a4.plots import (GRID, INK, INK2, MODEL_LABELS, MODEL_ORDER, VARIANT_LABELS, VIEW_TITLE, style)

VIEWS = ("heldout", "within", "all")
OVERALL = ["f1_macro", "balanced_accuracy", "mcc", "fpr", "detection_recall", "roc_auc_attack", "pr_auc_attack"]
XAI_COLS = ["sample_f1", "fp_share_shap", "sc_share_shap", "faith_k10_shap", "half_spearman_shap",
            "fp_share_permutation", "faith_k10_permutation", "local_change_rate", "local_spearman",
            "cue_rank_shap", "cue_rank_permutation"]
COL_A, COL_B = "#9aa5b1", "#257de0"


def parse_run(name):
    base, _, policy = name.partition("__")
    task, _, variant = base.partition("_")
    return task, variant, policy or "main"


def runs_of(ds_dir):
    out = {}
    if not ds_dir.is_dir():
        return out
    for run in sorted(p for p in ds_dir.iterdir() if p.is_dir()):
        for m in sorted(p for p in run.iterdir() if p.is_dir()):
            if (m / "metrics.json").exists() or any((m / f"metrics_{v}.json").exists() for v in VIEWS):
                out[(*parse_run(run.name), m.name)] = m
    return out


def read_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def metrics_view(run_dir, view):
    p = run_dir / f"metrics_{view}.json"
    return read_json(p) if p.exists() else None


def per_class_view(run_dir, view):
    p = run_dir / f"per_class_{view}.csv"
    return pd.read_csv(p) if p.exists() else None


def load_map(path):
    if not path:
        return {}
    m = read_json(path)
    if not isinstance(m, dict):
        raise SystemExit("--class-map bir JSON sözlüğü olmalı: {\"A'daki ad\": \"B'deki ad\"}")
    return m


def key_cols():
    return ["task", "variant", "policy", "model"]


def compare_overall(pairs):
    rows = []
    for k, (da, db) in pairs.items():
        for v in VIEWS:
            ma, mb = metrics_view(da, v), metrics_view(db, v)
            if ma is None and mb is None:
                continue
            r = dict(zip(key_cols(), k), view=v)
            for m in OVERALL:
                a = (ma or {}).get(m)
                b = (mb or {}).get(m)
                a = float(a) if isinstance(a, (int, float)) else np.nan
                b = float(b) if isinstance(b, (int, float)) else np.nan
                r[f"{m}_a"], r[f"{m}_b"], r[f"{m}_delta"] = a, b, b - a
            for side, mm in (("a", ma), ("b", mb)):
                mm = mm or {}
                r[f"n_benign_{side}"] = mm.get("n_benign")
                r[f"n_attack_{side}"] = mm.get("n_attack")
                r[f"n_classes_eval_{side}"] = mm.get("n_classes_eval")
            rows.append(r)
    return pd.DataFrame(rows)


def compare_per_class(pairs, cmap, min_support):
    rows = []
    for k, (da, db) in pairs.items():
        for v in VIEWS:
            pa, pb = per_class_view(da, v), per_class_view(db, v)
            if pa is None or pb is None:
                continue
            pa = pa.assign(cls=pa["class"].astype(str).map(lambda c: cmap.get(c, c)))
            pb = pb.assign(cls=pb["class"].astype(str))
            if pa["cls"].duplicated().any():
                dup = sorted(pa.loc[pa["cls"].duplicated(keep=False), "cls"].unique())
                raise SystemExit(f"--class-map birden çok sınıfı aynı ada eşliyor: {dup}. "
                                 "Bu betik sınıf birleştirmez; eşlemeyi bire bir yap.")
            m = pa.merge(pb, on="cls", how="outer", suffixes=("_a", "_b"))
            for _, x in m.iterrows():
                sa = x.get("support_a")
                sb = x.get("support_b")
                sa = 0 if pd.isna(sa) else int(sa)
                sb = 0 if pd.isna(sb) else int(sb)
                if pd.isna(x.get("class_a")):
                    status = "sadece_b"
                elif pd.isna(x.get("class_b")):
                    status = "sadece_a"
                elif sa >= min_support and sb >= min_support:
                    status = "karsilastirilabilir"
                elif sa == 0 and sb == 0:
                    status = "bu_gorunumde_yok"
                else:
                    status = "az_destek"
                r = dict(zip(key_cols(), k), view=v, cls=x["cls"],
                         class_a=x.get("class_a"), class_b=x.get("class_b"),
                         support_a=sa, support_b=sb, status=status)
                for met in ("f1", "recall", "precision"):
                    a = x.get(f"{met}_a")
                    b = x.get(f"{met}_b")
                    ok = status == "karsilastirilabilir"
                    r[f"{met}_a"] = a if sa > 0 else np.nan
                    r[f"{met}_b"] = b if sb > 0 else np.nan
                    r[f"{met}_delta"] = (b - a) if ok else np.nan
                rows.append(r)
    return pd.DataFrame(rows)


def topk(series_by_feature, k):
    s = series_by_feature.sort_values(ascending=False)
    return list(s.index[:k])


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else np.nan


def spearman(sa, sb):
    if len(sa) < 3 or np.ptp(sa.to_numpy()) == 0 or np.ptp(sb.to_numpy()) == 0:
        return np.nan
    return float(spearmanr(sa.to_numpy(), sb.reindex(sa.index).to_numpy()).statistic)


def flag_share(df, flag):
    s = df["share"].sum()
    return float(df.loc[df[flag].astype(bool), "share"].sum() / s) if s > 0 else np.nan


def split_common(a, b, fmap):
    sa = a.assign(feature=a["feature"].map(lambda f: fmap.get(f, f))).groupby("feature")["share"].sum()
    sb = b.groupby("feature")["share"].sum()
    common = sorted(set(sa.index) & set(sb.index))
    ta, tb = sa.sum(), sb.sum()
    oa = float(sa.drop(common).sum() / ta) if ta > 0 else np.nan
    ob = float(sb.drop(common).sum() / tb) if tb > 0 else np.nan
    ca, cb = sa.reindex(common), sb.reindex(common)
    ca = ca / ca.sum() if ca.sum() > 0 else ca
    cb = cb / cb.sum() if cb.sum() > 0 else cb
    return ca, cb, oa, ob, len(common)


def expl_row(a, b, fmap, k):
    ca, cb, oa, ob, n = split_common(a, b, fmap)
    ka, kb = topk(ca, k), topk(cb, k)
    fa, fb = topk(a.assign(feature=a["feature"].map(lambda f: fmap.get(f, f))).groupby("feature")["share"].sum(), k), \
        topk(b.groupby("feature")["share"].sum(), k)
    return {f"jaccard_top{k}": jaccard(ka, kb), "spearman_common": spearman(ca, cb),
            "same_top1": bool(ka and kb and ka[0] == kb[0]), "n_common": n,
            "share_only_a": oa, "share_only_b": ob,
            "fp_share_a": flag_share(a, "fingerprint"), "fp_share_b": flag_share(b, "fingerprint"),
            "sc_share_a": flag_share(a, "shortcut"), "sc_share_b": flag_share(b, "shortcut"),
            f"top{k}_a": ", ".join(fa), f"top{k}_b": ", ".join(fb)}


def compare_explanations(xpairs, k, fmap):
    rows = []
    for key, (xa, xb) in xpairs.items():
        ia, ib = xa / "importance.csv", xb / "importance.csv"
        if not (ia.exists() and ib.exists()):
            continue
        ta, tb = pd.read_csv(ia), pd.read_csv(ib)
        for meth in sorted(set(ta["method"]) & set(tb["method"])):
            rows.append(dict(zip(key_cols(), key), method=meth,
                             **expl_row(ta[ta["method"] == meth], tb[tb["method"] == meth], fmap, k)))
    return pd.DataFrame(rows)


def compare_per_class_expl(xpairs, cmap, fmap, k=5, min_n=20):
    rows = []
    for key, (xa, xb) in xpairs.items():
        pa, pb = xa / "per_class_shap.csv", xb / "per_class_shap.csv"
        if not (pa.exists() and pb.exists()):
            continue
        ta, tb = pd.read_csv(pa), pd.read_csv(pb)
        ta = ta.assign(cls=ta["class"].astype(str).map(lambda c: cmap.get(c, c)))
        tb = tb.assign(cls=tb["class"].astype(str))
        for c in sorted(set(ta["cls"]) & set(tb["cls"])):
            a, b = ta[ta["cls"] == c], tb[tb["cls"] == c]
            na, nb = int(a["n"].iloc[0]), int(b["n"].iloc[0])
            rows.append(dict(zip(key_cols(), key), cls=c, n_a=na, n_b=nb,
                             reliable=bool(na >= min_n and nb >= min_n), **expl_row(a, b, fmap, k)))
    return pd.DataFrame(rows)


def check_map(fmap, pairs):
    A, B = set(), set()
    for da, db in pairs.values():
        for d, S in ((da, A), (db, B)):
            f = d / "feature_importance.csv"
            if f.exists():
                S.update(pd.read_csv(f)["feature"].astype(str))
    if not A or not B:
        return [], []
    for x, y in fmap.items():
        if x not in A:
            print(f"  UYARI: eşlemedeki '{x}' A tarafının özelliklerinde yok")
        if y not in B:
            print(f"  UYARI: eşlemedeki '{y}' B tarafının özelliklerinde yok")
    A2 = {fmap.get(f, f) for f in A}
    return sorted(A2 - B - {"inj_spurious"}), sorted(B - A2 - {"inj_spurious"})


def compare_xai_summary(xai_root, a, b):
    p = xai_root / "xai_summary.csv"
    if not p.exists():
        return pd.DataFrame()
    s = pd.read_csv(p)
    cols = [c for c in XAI_COLS if c in s.columns]
    sa = s[s["dataset"] == a][key_cols() + cols]
    sb = s[s["dataset"] == b][key_cols() + cols]
    m = sa.merge(sb, on=key_cols(), suffixes=("_a", "_b"))
    for c in cols:
        m[f"{c}_delta"] = m[f"{c}_b"] - m[f"{c}_a"]
    return m


def model_sort(df):
    order = {m: i for i, m in enumerate(MODEL_ORDER)}
    return df.assign(_o=df["model"].map(lambda m: order.get(m, 99))).sort_values("_o").drop(columns="_o")


def fig_overall(ov, out, made, label_a, label_b, view="heldout", policy="main"):
    d = ov[(ov["view"] == view) & (ov["policy"] == policy)]
    for task in sorted(d["task"].unique()):
        t = model_sort(d[d["task"] == task])
        if t.empty:
            continue
        variants = [v for v in VARIANT_LABELS if v in set(t["variant"])]
        fig, axes = plt.subplots(1, len(variants), figsize=(4.2 * len(variants), 3.8), squeeze=False, sharey=True)
        for ax, var in zip(axes[0], variants):
            tv = t[t["variant"] == var]
            x = np.arange(len(tv))
            ax.bar(x - 0.2, tv["f1_macro_a"], 0.38, color=COL_A, label=label_a, zorder=2)
            ax.bar(x + 0.2, tv["f1_macro_b"], 0.38, color=COL_B, label=label_b, zorder=2)
            for xi, (va, vb) in enumerate(zip(tv["f1_macro_a"], tv["f1_macro_b"])):
                for dx, val in ((-0.2, va), (0.2, vb)):
                    if np.isfinite(val):
                        ax.annotate(f"{val:.2f}", (xi + dx, val), xytext=(0, 2), textcoords="offset points",
                                    ha="center", fontsize=7, color=INK)
            ax.set_xticks(x)
            ax.set_xticklabels([MODEL_LABELS.get(m, m) for m in tv["model"]], rotation=30, ha="right")
            ax.set_ylim(0, 1.08)
            ax.set_title(VARIANT_LABELS.get(var, var), fontsize=10, color=INK)
            style(ax)
        axes[0][0].set_ylabel("Macro-F1")
        axes[0][0].legend(frameon=False, fontsize=8, loc="lower left")
        nc = sorted({int(x) for x in pd.concat([t["n_classes_eval_a"], t["n_classes_eval_b"]]).dropna()})
        ncs = f", değerlendirilen sınıf sayısı {'/'.join(map(str, nc))}" if task == "multiclass" and nc else ""
        fig.suptitle(f"{label_a} ve {label_b}: Macro-F1 ({VIEW_TITLE[view]}, {task}{ncs})", fontsize=11, color=INK)
        fig.tight_layout()
        p = out / f"overall_f1_{task}_{view}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        made.append(p)


def fig_per_class(pc, out, made, label_a, label_b, variant="no_inject", policy="main"):
    d = pc[(pc["task"] == "multiclass") & (pc["variant"] == variant) & (pc["policy"] == policy)]
    for view in ("heldout", "within"):
        dv = d[(d["view"] == view) & (d["status"] == "karsilastirilabilir")]
        if dv.empty:
            continue
        piv = dv.pivot_table(index="cls", columns="model", values="f1_delta")
        models = [m for m in MODEL_ORDER if m in piv.columns]
        piv = piv[models]
        piv = piv.loc[piv.mean(axis=1).sort_values().index]
        sup = dv.groupby("cls")[["support_a", "support_b"]].max().reindex(piv.index)
        fig, ax = plt.subplots(figsize=(1.3 * len(models) + 4.5, 0.42 * len(piv) + 1.8))
        lim = max(0.05, float(np.nanmax(np.abs(piv.to_numpy()))))
        im = ax.imshow(piv.to_numpy(), cmap="RdBu", vmin=-lim, vmax=lim, aspect="auto")
        for i in range(piv.shape[0]):
            for j in range(piv.shape[1]):
                val = piv.iat[i, j]
                if np.isfinite(val):
                    ax.text(j, i, f"{val:+.2f}", ha="center", va="center", fontsize=8,
                            color="white" if abs(val) > lim * 0.6 else INK)
        ax.set_xticks(range(len(models)))
        ax.set_xticklabels([MODEL_LABELS.get(m, m) for m in models], rotation=30, ha="right", fontsize=8)
        ax.set_yticks(range(len(piv)))
        ax.set_yticklabels([f"{c}  (n={int(a)}/{int(b)})" for c, a, b in
                            zip(piv.index, sup["support_a"], sup["support_b"])], fontsize=8)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
        cb.set_label(f"F1 farkı ({label_b} − {label_a})", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        ax.set_title(f"Sınıf bazında F1 farkı, {VIEW_TITLE[view]} ({VARIANT_LABELS.get(variant, variant)})\n"
                     f"mavi: {label_b} daha iyi, kırmızı: {label_a} daha iyi; n = destek {label_a}/{label_b}",
                     fontsize=9.5, color=INK)
        fig.tight_layout()
        p = out / f"per_class_f1_delta_{view}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        made.append(p)


def fig_expl(ex, out, made, k, label_a, label_b):
    col = f"jaccard_top{k}"
    if ex.empty or col not in ex:
        return
    d = ex[(ex["method"] == "shap") & (ex["policy"] == "main")]
    if d.empty:
        d = ex[ex["policy"] == "main"]
    for task in sorted(d["task"].unique()):
        t = model_sort(d[d["task"] == task])
        variants = [v for v in VARIANT_LABELS if v in set(t["variant"])]
        models = [m for m in MODEL_ORDER if m in set(t["model"])]
        fig, ax = plt.subplots(figsize=(1.6 * len(models) + 3, 3.6))
        w = 0.8 / max(len(variants), 1)
        from a4.plots import VARIANT_COLORS
        for i, var in enumerate(variants):
            vals = [t.loc[(t["model"] == m) & (t["variant"] == var), col].mean() for m in models]
            ax.bar(np.arange(len(models)) + (i - (len(variants) - 1) / 2) * w, vals, w * 0.92,
                   color=VARIANT_COLORS.get(var, INK2), label=VARIANT_LABELS.get(var, var), zorder=2)
        ax.set_xticks(range(len(models)))
        ax.set_xticklabels([MODEL_LABELS.get(m, m) for m in models])
        ax.set_ylim(0, 1.05)
        ax.set_ylabel(f"İlk-{k} örtüşmesi (Jaccard)")
        ax.set_title(f"SHAP ilk-{k} özellik listesi {label_a} ve {label_b} arasında ne kadar aynı? ({task})\n"
                     "1 = aynı özellikler, 0 = hiç ortak yok", fontsize=9.5, color=INK)
        ax.legend(frameon=False, fontsize=8, ncol=len(variants), loc="upper center", bbox_to_anchor=(0.5, -0.12))
        style(ax)
        fig.tight_layout()
        p = out / f"shap_top{k}_overlap_{task}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        made.append(p)


def fig_fp(ex, out, made, label_a, label_b):
    if ex.empty:
        return
    d = ex[(ex["method"] == "shap") & (ex["policy"] == "main") & (ex["variant"] != "no_fingerprint")]
    if d.empty:
        return
    fig, ax = plt.subplots(figsize=(4.6, 4.4))
    from a4.plots import VARIANT_COLORS
    for var, g in d.groupby("variant"):
        ax.scatter(g["fp_share_a"], g["fp_share_b"], s=30, color=VARIANT_COLORS.get(var, INK2),
                   label=VARIANT_LABELS.get(var, var), zorder=3, edgecolor="white", linewidth=0.5)
    ax.plot([0, 1], [0, 1], color=GRID, zorder=1)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel(f"Parmak izi payı, {label_a}")
    ax.set_ylabel(f"Parmak izi payı, {label_b}")
    ax.set_title(f"SHAP'te parmak izi özelliklerinin payı\nçizginin üstü: {label_b} tarafında daha çok",
                 fontsize=9.5, color=INK)
    ax.legend(frameon=False, fontsize=8)
    style(ax)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    fig.tight_layout()
    p = out / "shap_fingerprint_share.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    made.append(p)


def fmt(x, nd=3):
    return "–" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{nd}f}"


def summary_md(a, b, ov, pc, ex, pce, xs, k, min_support, cmap, fmap, only_a, only_b):
    L = [f"# A6 karşılaştırma: {a} ve {b}", "",
         f"Fark = {b} − {a}. Pozitif fark: {b} tarafında değer daha yüksek.",
         "İki sürümün test bölmeleri ayrı yapıldı; bu satır satır eşli bir karşılaştırma değil.",
         f"Sınıf bazında sadece iki tarafta da en az {min_support} test satırı olan sınıflar karşılaştırıldı.", ""]
    if cmap:
        L += ["Sınıf adı eşlemesi: " + ", ".join(f"{x} → {y}" for x, y in cmap.items()), ""]
    if fmap:
        L += [f"Özellik adları {len(fmap)} eşleme ile {b} adlarına çevrildi (ör. Destination Port → Dst Port).", ""]
    if only_a or only_b:
        L += [f"Sadece {a} tarafında olan özellikler: {', '.join(only_a) or '–'}",
              f"Sadece {b} tarafında olan özellikler: {', '.join(only_b) or '–'}",
              "Açıklama örtüşmesi (Jaccard, Spearman) ortak özellikler üzerinde hesaplanır; "
              "tek tarafta olan özelliklerin payı share_only_a/b sütunlarında.", ""]
    if not ov.empty:
        L += ["## Genel başarı (held-out, main policy, Macro-F1)", ""]
        d = model_sort(ov[(ov["view"] == "heldout") & (ov["policy"] == "main")])
        L += ["| task | variant | model | " + a + " | " + b + " | fark |", "|---|---|---|---|---|---|"]
        for _, r in d.iterrows():
            L.append(f"| {r['task']} | {r['variant']} | {r['model']} | {fmt(r['f1_macro_a'])} | "
                     f"{fmt(r['f1_macro_b'])} | {fmt(r['f1_macro_delta'])} |")
        L.append("")
    if not pc.empty:
        st = pc[(pc["policy"] == "main") & (pc["task"] == "multiclass")]
        only = sorted(set(st.loc[st["status"] == "sadece_a", "cls"]))
        onlyb = sorted(set(st.loc[st["status"] == "sadece_b", "cls"]))
        L += ["## Sınıflar", ""]
        if only:
            L.append(f"- Sadece {a} tarafında olan sınıflar: {', '.join(only)}")
        if onlyb:
            L.append(f"- Sadece {b} tarafında olan sınıflar: {', '.join(onlyb)}")
        for view in ("heldout", "within"):
            c = st[(st["view"] == view) & (st["status"] == "karsilastirilabilir") & (st["variant"] == "no_inject")]
            if c.empty:
                L.append(f"- {VIEW_TITLE[view]}: karşılaştırılabilir sınıf yok")
                continue
            g = c.groupby("cls")["f1_delta"].mean().sort_values()
            parts = [f"{i} {v:+.2f}" for i, v in g.items()]
            L.append(f"- {VIEW_TITLE[view]}, no_inject, modeller ortalaması F1 farkı: " + "; ".join(parts))
        L.append("")
    if not ex.empty:
        L += [f"## Açıklamalar (global, ilk-{k})", ""]
        d = ex[ex["policy"] == "main"]
        g = d.groupby("method").agg(n=("model", "size"), jac=(f"jaccard_top{k}", "mean"),
                                    rho=("spearman_common", "mean"), top1=("same_top1", "mean"),
                                    oa=("share_only_a", "mean"), ob=("share_only_b", "mean"))
        L += [f"| yöntem | koşu | ort. Jaccard ilk-{k} | ort. Spearman (tüm ortak) | ilk özellik aynı "
              f"| tek tarafta kalan pay {a} / {b} |", "|---|---|---|---|---|---|"]
        for m, r in g.iterrows():
            L.append(f"| {m} | {int(r['n'])} | {fmt(r['jac'], 2)} | {fmt(r['rho'], 2)} | {r['top1']:.0%} "
                     f"| {fmt(r['oa'], 2)} / {fmt(r['ob'], 2)} |")
        L.append("")
    if not pce.empty:
        r = pce[pce["reliable"]]
        if not r.empty:
            g = r.groupby("cls")["jaccard_top5"].mean().sort_values()
            L += ["## Sınıf bazında SHAP ilk-5 örtüşmesi (modeller ve varyantlar ortalaması)", "",
                  "; ".join(f"{i} {v:.2f}" for i, v in g.items()), ""]
    if not xs.empty:
        L += ["## A5 metrikleri (main policy, ortalama fark)", ""]
        cols = [c for c in xs.columns if c.endswith("_delta")]
        d = xs[xs["policy"] == "main"][cols].mean()
        for c, v in d.items():
            L.append(f"- {c[:-6]}: {fmt(v)}")
        L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A6: iki veri sürümünün (ör. CICIDS2017 orijinal/düzeltilmiş) karşılaştırması")
    ap.add_argument("--root", required=True, help="a4 sonuç klasörü, ör. results/v3/group_a")
    ap.add_argument("--a", default="cicids2017_orig")
    ap.add_argument("--b", default="cicids2017_corrected")
    ap.add_argument("--xai", action="append",
                    help="a5 çıktı klasörü; birden çok verilebilir (varsayılan: <root>/xai)")
    ap.add_argument("--map", help="JSON: {feature_map: {A adı: B adı}, class_map: {...}}. "
                    "Varsayılan çift için a6/cicids2017_map.json otomatik kullanılır.")
    ap.add_argument("--min-support", type=int, default=20)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    root = Path(args.root)
    ra, rb = runs_of(root / args.a), runs_of(root / args.b)
    if not ra or not rb:
        raise SystemExit(f"{root} altında {args.a} ya da {args.b} koşusu bulunamadı")
    pairs = {k: (ra[k], rb[k]) for k in sorted(set(ra) & set(rb))}
    if not pairs:
        raise SystemExit("İki veri setinde ortak (task, variant, policy, model) koşusu yok")
    map_path = args.map
    if map_path is None and (args.a, args.b) == ("cicids2017_orig", "cicids2017_corrected"):
        map_path = Path(__file__).with_name("cicids2017_map.json")
    mp = load_map(map_path)
    fmap, cmap = mp.get("feature_map", {}), mp.get("class_map", {})
    only_a, only_b = check_map(fmap, pairs)
    if fmap:
        print(f"  özellik eşlemesi: {len(fmap)} ad ({map_path})")
    if only_a or only_b:
        print(f"  sadece {args.a}: {len(only_a)} özellik, sadece {args.b}: {len(only_b)} özellik")
    else:
        print("  özellik adları birebir eşleşiyor")
    out = Path(args.out) if args.out else root / "a6_compare" / f"{args.a}__vs__{args.b}"
    fig_dir = out / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    print(f"{len(pairs)} eşli koşu ({len(ra)} {args.a}, {len(rb)} {args.b})")

    ov = compare_overall(pairs)
    pc = compare_per_class(pairs, cmap, args.min_support)

    xai_roots = [Path(x) for x in (args.xai or [root / "xai"])]
    ex, pce, xs = [], [], []
    for xr in xai_roots:
        xa, xb = runs_of_xai(xr / args.a), runs_of_xai(xr / args.b)
        xp = {k: (xa[k], xb[k]) for k in sorted(set(xa) & set(xb))}
        if not xp:
            print(f"  {xr}: eşli açıklama yok, atlandı")
            continue
        tag = xr.name
        ex.append(compare_explanations(xp, args.top, fmap).assign(xai=tag))
        pce.append(compare_per_class_expl(xp, cmap, fmap).assign(xai=tag))
        xs.append(compare_xai_summary(xr, args.a, args.b).assign(xai=tag))
        print(f"  {xr}: {len(xp)} eşli açıklama")
    ex = pd.concat(ex, ignore_index=True) if ex else pd.DataFrame()
    pce = pd.concat(pce, ignore_index=True) if pce else pd.DataFrame()
    xs = pd.concat(xs, ignore_index=True) if xs else pd.DataFrame()

    for name, df in (("overall", ov), ("per_class", pc), ("explanations", ex),
                     ("per_class_expl", pce), ("xai_metrics", xs)):
        if not df.empty:
            df.to_csv(out / f"{name}.csv", index=False)

    made = []
    la, lb = short_label(args.a), short_label(args.b)
    for view in ("heldout", "within"):
        fig_overall(ov, fig_dir, made, la, lb, view)
    fig_per_class(pc, fig_dir, made, la, lb)
    first = ex[ex["xai"] == ex["xai"].iloc[0]] if not ex.empty else ex
    fig_expl(first, fig_dir, made, args.top, la, lb)
    fig_fp(first, fig_dir, made, la, lb)

    md = summary_md(args.a, args.b, ov, pc, first, pce[pce["xai"] == pce["xai"].iloc[0]] if not pce.empty else pce,
                    xs[xs["xai"] == xs["xai"].iloc[0]] if not xs.empty else xs, args.top, args.min_support,
                    cmap, fmap, only_a, only_b)
    (out / "summary.md").write_text(md, encoding="utf-8")
    print(f"{len(made)} grafik, tablolar ve summary.md -> {out}")


def runs_of_xai(ds_dir):
    out = {}
    if not ds_dir.is_dir():
        return out
    for run in sorted(p for p in ds_dir.iterdir() if p.is_dir()):
        for m in sorted(p for p in run.iterdir() if p.is_dir()):
            if (m / "xai.json").exists():
                out[(*parse_run(run.name), m.name)] = m
    return out


def short_label(ds):
    return {"cicids2017_orig": "Orijinal", "cicids2017_corrected": "Düzeltilmiş"}.get(ds, ds)


if __name__ == "__main__":
    main()
