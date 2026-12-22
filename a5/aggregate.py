import argparse
from pathlib import Path

import pandas as pd

from .common import clean, load_json, run_name, wilson

METHOD_ORDER = ["model", "shap", "permutation", "lime_disc", "lime_cont"]


def load_results(xai_root):
    out = []
    for p in sorted(Path(xai_root).glob("*/*/*/xai.json")):
        j = load_json(p)
        j["_dir"] = str(p.parent)
        out.append(j)
    return out


def heldout_ok(m):
    return bool(m.get("heldout_evaluable")) and m.get("f1_macro") is not None and m.get("fpr") is not None


def view_metrics(m, view):
    if view == "heldout":
        return m.get("f1_macro"), m.get("fpr"), m.get("n_benign")
    return m.get("all_f1_macro"), m.get("all_fpr"), m.get("all_n_benign")


def a4_metrics(root, dataset, task, variant, policy, model):
    p = Path(root) / dataset / run_name(task, variant, policy) / model / "metrics.json"
    return load_json(p) if p.exists() else None


def roc_auc(m):
    if m is None:
        return None
    v = m.get("roc_auc_attack") if heldout_ok(m) else m.get("all_roc_auc_attack")
    return clean(v)


def eligibility(root, j, el):
    auc = roc_auc(a4_metrics(root, j["dataset"], j["task"], "no_inject", j["policy"], j["model"]))
    thr = el["min_roc_auc"]
    return {"roc_auc_no_inject": auc, "eligible": None if auc is None else bool(auc >= thr)}


def heldout_coverage(root, res):
    rows, seen = [], set()
    for j in res:
        key = (j["dataset"], j["task"], j["policy"])
        if j["task"] != "multiclass" or key in seen:
            continue
        m = a4_metrics(root, j["dataset"], j["task"], "no_inject", j["policy"], j["model"])
        if m is None:
            continue
        seen.add(key)
        n_tr, n_ev = m.get("n_classes"), m.get("n_classes_eval")
        rows.append({"dataset": j["dataset"], "task": j["task"], "policy": j["policy"], "n_classes_train": n_tr,
                     "n_classes_heldout": n_ev, "few_heldout_classes": bool(n_tr and n_ev is not None and n_ev < n_tr / 2),
                     "heldout_classes": ", ".join(m.get("classes_eval") or [])})
    return pd.DataFrame(rows)


def uses_cue(root, j, thr):
    base = Path(root) / j["dataset"]
    pa = base / run_name(j["task"], "no_inject", j["policy"]) / j["model"] / "metrics.json"
    pb = base / run_name(j["task"], "with_inj_spurious", j["policy"]) / j["model"] / "metrics.json"
    row = {"a4_found": pa.exists() and pb.exists()}
    if not row["a4_found"]:
        row["uses_cue"] = None
        return row
    ma, mb = load_json(pa), load_json(pb)
    view = "heldout" if heldout_ok(ma) and heldout_ok(mb) else "all"
    fa, pa_, na = view_metrics(ma, view)
    fb, pb_, nb = view_metrics(mb, view)
    row.update(view=view, f1_no_inject=clean(fa), f1_with_cue=clean(fb), fpr_no_inject=clean(pa_),
               fpr_with_cue=clean(pb_), n_benign=na)
    d_f1 = None if fa is None or fb is None else fa - fb
    d_fpr = None if pa_ is None or pb_ is None else pb_ - pa_
    row["delta_f1"], row["delta_fpr"] = clean(d_f1), clean(d_fpr)
    sig = False
    if d_fpr is not None and na and nb:
        lo_b, _ = wilson(round(pb_ * nb), nb)
        _, hi_a = wilson(round(pa_ * na), na)
        sig = lo_b is not None and hi_a is not None and lo_b > hi_a
        row["fpr_ci_separated"] = bool(sig)
    by_f1 = d_f1 is not None and d_f1 >= thr["delta_f1"]
    by_fpr = d_fpr is not None and d_fpr >= thr["delta_fpr"] and sig
    row["uses_by_f1"], row["uses_by_fpr"] = bool(by_f1), bool(by_fpr)
    opp_sig = False
    if d_fpr is not None and na and nb:
        _, hi_b = wilson(round(pb_ * nb), nb)
        lo_a, _ = wilson(round(pa_ * na), na)
        opp_sig = hi_b is not None and lo_a is not None and hi_b < lo_a
    rev_f1 = d_f1 is not None and d_f1 <= -thr["delta_f1"]
    rev_fpr = d_fpr is not None and d_fpr <= -thr["delta_fpr"] and opp_sig
    row["reverse_by_f1"], row["reverse_by_fpr"] = bool(rev_f1), bool(rev_fpr)
    if d_f1 is None and d_fpr is None:
        row["uses_cue"], row["cue_status"], row["cue_reason"] = None, "yok", "A4 metriği yok"
    elif by_f1 or by_fpr:
        row["uses_cue"], row["cue_status"], row["cue_reason"] = True, "kullanıyor", ""
    elif rev_f1 or rev_fpr:
        row["uses_cue"], row["cue_status"] = None, "belirsiz"
        row["cue_reason"] = "ipucuyla eğitilen model held-out'ta daha iyi (ΔF1/ΔFPR ters yönde eşiği aşıyor)"
    else:
        row["uses_cue"], row["cue_status"], row["cue_reason"] = False, "kullanmıyor", ""
    return row


def summary_rows(root, res, el):
    rows = []
    for j in res:
        r = {k: j.get(k) for k in ("dataset", "task", "variant", "policy", "model", "n_sample", "n_features",
                                   "sample_f1", "total_s")}
        r.update(eligibility(root, j, el))
        loc = j.get("local_stability") or {}
        r["local_change_rate"] = loc.get("prediction_change_rate")
        r["local_eps"] = loc.get("eps")
        r["local_spearman"] = loc.get("spearman_mean")
        r["local_top10"] = loc.get("top10_overlap_mean")
        for m in METHOD_ORDER:
            r[f"fp_share_{m}"] = (j.get("fingerprint_share") or {}).get(m)
            r[f"sc_share_{m}"] = (j.get("shortcut_share") or {}).get(m)
            r[f"half_spearman_{m}"] = ((j.get("split_half") or {}).get(m) or {}).get("spearman")
            r[f"cue_rank_{m}"] = (j.get("cue_rank") or {}).get(m)
        for f in j.get("faithfulness", []):
            r[f"faith_k{f['k']}_{f['method']}"] = f["faithfulness"]
        r["cue_flip_rate"] = j.get("cue_flip_rate")
        r["n_warnings"] = len(j.get("warnings", []))
        rows.append(r)
    return pd.DataFrame(rows)


def agreement_rows(res):
    rows = []
    for j in res:
        for a in j.get("agreement", []):
            rows.append({k: j[k] for k in ("dataset", "task", "variant", "policy", "model")} | a)
    return pd.DataFrame(rows)


def cue_rows(root, res, cfg):
    rows = []
    det = cfg["cue_detect_rank"]
    for j in res:
        if not j.get("has_cue"):
            continue
        r = {k: j[k] for k in ("dataset", "task", "policy", "model")}
        r.update(uses_cue(root, j, cfg["uses_cue"]))
        r.update(eligibility(root, j, cfg["eligibility"]))
        if r["eligible"] is False and r.get("cue_status") in ("kullanıyor", "kullanmıyor"):
            r["uses_cue"], r["cue_status"] = None, "belirsiz"
            r["cue_reason"] = (f"no_inject modeli şanstan ayrışmıyor (ROC-AUC {r['roc_auc_no_inject']:.3f} < "
                               f"{cfg['eligibility']['min_roc_auc']})")
        r["cue_flip_rate"] = j.get("cue_flip_rate")
        r["cue_shuffle_f1_drop"] = j.get("cue_shuffle_f1_drop")
        r["n_features"] = j.get("n_features")
        for m in METHOD_ORDER:
            rk = (j.get("cue_rank") or {}).get(m)
            r[f"rank_{m}"] = rk
            if rk is None or r.get("uses_cue") is None:
                r[f"verdict_{m}"] = None
            else:
                found = rk <= det
                r[f"verdict_{m}"] = ("TP" if found else "FN") if r["uses_cue"] else ("FP" if found else "TN")
        rows.append(r)
    return pd.DataFrame(rows)


def reliability(cue):
    rows = []
    if cue.empty:
        return pd.DataFrame()
    for m in METHOD_ORDER:
        c = f"verdict_{m}"
        if c not in cue or cue[c].isna().all():
            continue
        v = cue[c].value_counts()
        tp, fn, fp, tn = (int(v.get(x, 0)) for x in ("TP", "FN", "FP", "TN"))
        rows.append({"method": m, "TP": tp, "FN": fn, "FP": fp, "TN": tn,
                     "recall_when_used": tp / (tp + fn) if tp + fn else None,
                     "false_alarm_when_unused": fp / (fp + tn) if fp + tn else None,
                     "median_rank_when_used": float(cue.loc[cue["uses_cue"] == True, f"rank_{m}"].median())
                     if (cue["uses_cue"] == True).any() else None})
    return pd.DataFrame(rows)


def per_class_fp(xai_root, res):
    rows = []
    for j in res:
        p = Path(j["_dir"]) / "per_class_shap.csv"
        if not p.exists():
            continue
        t = pd.read_csv(p)
        for cls, g in t.groupby("class"):
            top = g.sort_values("rank").head(5)
            rows.append({k: j[k] for k in ("dataset", "task", "variant", "policy", "model")} | {
                "class": cls, "n": int(g["n"].iloc[0]),
                "fingerprint_share": float(g.loc[g["fingerprint"], "share"].sum()),
                "shortcut_share": float(g.loc[g["shortcut"], "share"].sum()),
                "top5": ", ".join(f"{f}{'*' if fp else ''}" for f, fp in zip(top["feature"], top["fingerprint"]))})
    return pd.DataFrame(rows)


def md(df, cols=None, n=None):
    if df.empty:
        return "_yok_"
    d = df[cols] if cols else df
    if n:
        d = d.head(n)
    return d.to_markdown(index=False, floatfmt=".3f")


def main(argv=None):
    ap = argparse.ArgumentParser(description="A5 sonuçlarını topla")
    ap.add_argument("--root", required=True, help="a4 sonuç klasörü, ör. results/v3/group_a")
    ap.add_argument("--config", default="a5/config.json")
    ap.add_argument("--xai", help="varsayılan: <root>/xai")
    args = ap.parse_args(argv)
    cfg = load_json(args.config)
    root = Path(args.root)
    xai = Path(args.xai) if args.xai else root / "xai"
    res = load_results(xai)
    if not res:
        raise SystemExit(f"{xai} altında xai.json yok. Önce python -m a5.run çalıştır.")
    summ = summary_rows(root, res, cfg["eligibility"])
    agr = agreement_rows(res)
    cue = cue_rows(root, res, cfg)
    rel = reliability(cue)
    pcf = per_class_fp(xai, res)
    cov = heldout_coverage(root, res)
    cov.to_csv(xai / "heldout_coverage.csv", index=False)
    inel = summ[summ["eligible"] == False][["dataset", "task", "model", "roc_auc_no_inject"]].drop_duplicates()
    keys = set(map(tuple, inel[["dataset", "task", "model"]].to_numpy())) if not inel.empty else set()
    if keys and not agr.empty:
        agr = agr.assign(eligible=[(d, t, m) not in keys for d, t, m in zip(agr["dataset"], agr["task"], agr["model"])])
    summ.to_csv(xai / "xai_summary.csv", index=False)
    agr.to_csv(xai / "agreement.csv", index=False)
    cue.to_csv(xai / "cue_table.csv", index=False)
    rel.to_csv(xai / "explainer_reliability.csv", index=False)
    pcf.to_csv(xai / "per_class_fingerprint.csv", index=False)

    warn = []
    for j in res:
        for w in j.get("warnings", []):
            warn.append(f"- {j['dataset']} | {j['task']} | {j['variant']} | {j['model']}: {w}")
    det = cfg["cue_detect_rank"]
    lines = [f"# A5 özet ({cfg['version']})", "",
             f"Koşu sayısı: {len(res)}. Açıklamalar `{', '.join(sorted({j.get('explain_split', cfg['explain_split']) for j in res}))}` split'inde hesaplandı.", "",
             "## Sahte ipucu testi (RQ2 cevap anahtarı)", "",
             f"`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious "
             f"karşılaştırması. ΔF1 ≥ {cfg['uses_cue']['delta_f1']} ya da ΔFPR ≥ {cfg['uses_cue']['delta_fpr']} "
             f"(Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. "
             f"Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject "
             f"modelinin held-out ROC-AUC'si {cfg['eligibility']['min_roc_auc']} altındaysa durum 'belirsiz' olur ve "
             f"doğru/yanlış sayımına girmez. "
             f"Bir yöntem ipucunu ilk {det} sırada gösterirse 'buldu' sayılır.", "",
             md(cue, [c for c in ["dataset", "task", "model", "view", "delta_f1", "delta_fpr", "n_benign", "cue_status",
                                  "roc_auc_no_inject", "cue_flip_rate"] + [f"rank_{m}" for m in METHOD_ORDER]
                      if c in cue.columns]), "",
             "## Yöntem güvenilirliği", "", md(rel), "",
             "## Açıklamaya alınmayan modeller", "",
             f"no_inject modelinin held-out ROC-AUC'si {cfg['eligibility']['min_roc_auc']} altında: model saldırıyı "
             "şanstan iyi ayıramıyor, açıklaması RQ2 kanıtı sayılmaz. Bu modeller ortalamalardan, uyumdan ve ipucu "
             "sayımından çıkarılır; ham sonuçları xai_summary.csv'de durur.", "",
             md(inel) if not inel.empty else "- yok", "",
             "## Held-out sınıf kapsamı (multiclass)", "",
             "Held-out testte eğitimdeki sınıfların yarısından azı varsa multiclass held-out sonuçları o birkaç sınıfın "
             "ayrımını ölçer; diğer veri setleriyle ortalamaya katılmamalı, ayrı raporlanmalı.", "",
             md(cov) if not cov.empty else "- multiclass yok", "",
             "## Ortalama metrikler (no_inject, main, açıklamaya alınan modeller)", ""]
    base = summ[(summ["variant"] == "no_inject") & (summ["policy"] == "main") & (summ["eligible"] != False)]
    if not base.empty:
        cols = [c for c in base.columns if c.startswith(("faith_k5_", "half_spearman_", "fp_share_"))]
        cols += ["local_spearman", "local_change_rate"]
        g = base.groupby(["dataset", "task"])[[c for c in cols if c in base.columns]].mean(numeric_only=True)
        lines += [g.reset_index().to_markdown(index=False, floatfmt=".3f"), ""]
    if not agr.empty:
        ag = agr[agr["eligible"]] if "eligible" in agr else agr
        a = ag[ag["variant"] == "no_inject"].groupby(["a", "b"])[["spearman", "top10_overlap"]].mean().reset_index()
        lines += ["## Yöntemler arası uyum (no_inject ortalaması)", "", md(a), ""]
    if not pcf.empty:
        lines += ["## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)", "",
                  md(pcf[pcf["variant"] == "no_inject"].sort_values("fingerprint_share", ascending=False),
                     ["dataset", "task", "model", "class", "n", "fingerprint_share", "shortcut_share", "top5"], 20),
                  "", "`*` = fingerprint feature", ""]
    lines += ["## Uyarılar", ""] + (warn or ["- yok"])
    (xai / "xai_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(res)} koşu toplandı -> {xai / 'xai_summary.md'}")
    if not cue.empty:
        print(cue[[c for c in ["dataset", "task", "model", "cue_status", "rank_shap", "rank_permutation", "rank_lime_disc",
                               "rank_lime_cont"] if c in cue.columns]].to_string(index=False))


if __name__ == "__main__":
    main()
