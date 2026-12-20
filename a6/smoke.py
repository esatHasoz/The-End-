import argparse
import json
import shutil
import tempfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from a4 import run as a4run
from a5 import explain
from a5 import run as a5run
from a5.smoke import build

from a4 import models
from sklearn.utils.class_weight import compute_sample_weight

from . import check_models, compare

N_CHECKS = 10


def read(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A6 kabul testi (sahte veri)")
    ap.add_argument("--keep", action="store_true", help="geçici klasörü silme")
    args = ap.parse_args(argv)
    base = Path(tempfile.mkdtemp(prefix="a6_smoke_"))
    print(f"geçici klasör: {base}")
    checks = []
    try:
        data_root, a4cfg = build(base)
        res = base / "res"
        print("== a4: A6 modelleri eğitiliyor (quick)")
        a4run.main(["--config", str(a4cfg), "--data-root", str(data_root), "--out", str(res),
                    "--model-set", "a6_models", "--quick"])
        ds = res / "smoke"
        got = {(p.parent.parent.name, p.parent.name) for p in ds.glob("*/*/model.joblib")}
        runs = sorted({r for r, _ in got})
        want = {(r, m) for r in runs for m in ("ebm", "mlp")} | {(r, "iforest") for r in runs if r.startswith("binary")}
        bad_if = sorted(r for r, m in got if m == "iforest" and not r.startswith("binary"))
        checks.append((f"1. {len(got)} model eğitildi; EBM/MLP her koşuda, IF sadece binary {bad_if or ''}",
                       got == want and not bad_if and len(runs) >= 4))

        b = joblib.load(ds / "binary_no_inject" / "iforest" / "model.joblib")
        m, pp, feats = b["model"], b["preprocessor"], b["features"]
        val = pd.read_parquet(data_root / "smoke" / "val.parquet")
        vb = val[val["Label"] == "BENIGN"]
        fpr = float(np.mean(m.predict(pp.transform(vb[feats]))))
        met = read(ds / "binary_no_inject" / "iforest" / "metrics_heldout.json")
        checks.append((f"2. IF val benign FPR {fpr:.4f} (<= 0.01), eşik kaynağı {m.threshold_source_}, "
                       f"held-out ROC-AUC {met.get('roc_auc_attack')}",
                       fpr <= 0.01 + 1e-9 and m.threshold_source_ == "val_benign"
                       and isinstance(met.get("roc_auc_attack"), float)))

        ok3 = []
        for task in ("binary", "multiclass"):
            b = joblib.load(ds / f"{task}_no_inject" / "ebm" / "model.joblib")
            A = b["preprocessor"].transform(val[b["features"]].iloc[:300])
            phi = explain.ebm_contributions(b["model"], A)
            dec = np.asarray(b["model"].decision_function(A))
            dec = dec[:, None] if dec.ndim == 1 else dec
            ok3.append(float(np.max(np.abs(phi.sum(1) + np.asarray(b["model"].intercept_) - dec))))
        checks.append((f"3. EBM toplamsallık hatası en fazla {max(ok3):.2e}", max(ok3) < 1e-3))

        b = joblib.load(ds / "multiclass_no_inject" / "mlp" / "model.joblib")
        A = b["preprocessor"].transform(val[b["features"]].iloc[:60])
        explain.KERNEL_SETTINGS["nsamples"] = 200
        bg = A[:20]
        phi1 = explain.shap_values("mlp", b["model"], A[20:26], False, background=bg)
        phi2 = explain.shap_values("mlp", b["model"], A[20:26], False, background=bg)
        e = explain._explainer("mlp", b["model"], bg)[0].expected_value
        err = float(np.max(np.abs(phi1.sum(1) + np.asarray(e)[None, :] - b["model"].predict_proba(A[20:26]))))
        checks.append((f"4. MLP KernelSHAP toplamsallık hatası {err:.2e}, tekrar aynı: {np.array_equal(phi1, phi2)}",
                       err < 1e-4 and np.array_equal(phi1, phi2)))

        print("== a5: yeni modeller açıklanıyor (val)")
        a5run.main(["--root", str(res), "--data-root", str(data_root), "--a4-config", str(a4cfg), "--quick"])
        xs = sorted((res / "xai" / "smoke").glob("*/*/xai.json"))
        cue = read(res / "xai" / "smoke" / "binary_with_inj_spurious" / "ebm" / "xai.json")["cue_rank"].get("shap")
        checks.append((f"5. a5 val: {len(xs)}/{len(got)} koşu bitti; EBM sahte ipucu SHAP sırası {cue}",
                       len(xs) == len(got) and cue == 1))

        print("== a5: held-out test üzerinde açıklama")
        a5run.main(["--root", str(res), "--data-root", str(data_root), "--a4-config", str(a4cfg), "--quick",
                    "--split", "test", "--view", "heldout"])
        xt = sorted((res / "xai_test_heldout" / "smoke").glob("*/*/xai.json"))
        n_exp = sum(1 for r, _ in got if "with_inj_spurious" not in r)
        sp = {read(p)["explain_split"] for p in xt}
        inj = [p for p in xt if "with_inj_spurious" in str(p)]
        checks.append((f"6. a5 held-out: {len(xt)}/{n_exp} koşu, explain_split {sp}, sahte ipuçlu koşu {len(inj)}",
                       len(xt) == n_exp and sp == {"test:heldout"} and not inj))

        from a5 import aggregate, plots
        xh = res / "xai_test_heldout"
        aggregate.main(["--root", str(res), "--xai", str(xh)])
        plots.main(["--root", str(res), "--xai", str(xh)])
        nfig_h = len(list(xh.rglob("*.png")))
        checks.append((f"7. held-out aggregate ve plots hatasız ({nfig_h} grafik, xai_summary {(xh / 'xai_summary.csv').exists()})",
                       nfig_h > 0 and (xh / "xai_summary.csv").exists()))

        print("== a6.check_models")
        check_models.main(["--root", str(res), "--data-root", str(data_root)])
        x = read(res / "xai" / "smoke" / "multiclass_no_inject" / "mlp" / "xai.json")
        tw, ew = x.get("trained_with", {}), x.get("explained_with", {})
        checks.append((f"8. modeller yüklenip tahmin yaptı; xai.json eğitim sklearn {tw.get('sklearn')}, "
                       f"açıklama sklearn {ew.get('sklearn')}", bool(tw.get("sklearn")) and bool(ew.get("sklearn"))))

        yb = np.array([0] * 20000 + [1] * 5 + [2] * 500)
        wb = models.clip_weights(compute_sample_weight("balanced", yb), 100)
        env = read(ds / "multiclass_no_inject" / "mlp" / "env.json")
        mwr = {m: read(ds / "multiclass_no_inject" / m / "env.json")["model_cfg"].get("max_weight_ratio") for m in ("ebm", "mlp")}
        checks.append((f"9. ağırlık kırpma: en büyük/ortalama {wb.max() / wb.mean():.1f} (<= 100), env.json max_weight_ratio {mwr}",
                       wb.max() / wb.mean() <= 100 + 1e-6 and abs(wb.mean() - 1) < 1e-9 and set(mwr.values()) == {100}
                       and env["model_cfg"].get("class_weight") == "balanced"))

        print("== a6.compare (kendi kopyasıyla)")
        shutil.copytree(ds, res / "smoke_copy")
        shutil.copytree(res / "xai" / "smoke", res / "xai" / "smoke_copy")
        aggregate.main(["--root", str(res)])
        compare.main(["--root", str(res), "--a", "smoke", "--b", "smoke_copy"])
        out = res / "a6_compare" / "smoke__vs__smoke_copy"
        ov = pd.read_csv(out / "overall.csv")
        ex = pd.read_csv(out / "explanations.csv")
        dmax = float(ov.filter(like="_delta").abs().max().max())
        jmin = float(ex["jaccard_top10"].min())
        nfig = len(list((out / "figures").glob("*.png")))
        checks.append((f"10. a6.compare: en büyük fark {dmax}, en küçük örtüşme {jmin}, {nfig} grafik",
                       dmax == 0 and jmin == 1 and nfig > 0))
    finally:
        print("\n== A6 KABUL TESTİ")
        ok = len(checks) == N_CHECKS
        for msg, good in checks:
            print(f"  {'GEÇTİ' if good else 'KALDI'}  {msg}")
            ok &= bool(good)
        if len(checks) < N_CHECKS:
            print(f"  KALDI  test {len(checks) + 1}. adımda hata verdi (yukarıdaki hata mesajına bak)")
        print("SONUÇ: " + ("HEPSİ GEÇTİ" if ok else "BAŞARISIZ"))
        if not args.keep:
            shutil.rmtree(base, ignore_errors=True)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
