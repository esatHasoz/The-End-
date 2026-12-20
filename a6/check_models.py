import argparse
import json
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn


def trained_version(model_dir, model):
    env = model_dir / "env.json"
    if env.exists():
        v = json.loads(env.read_text(encoding="utf-8")).get("sklearn")
        if v:
            return v
    inner = getattr(model, "iforest_", model)
    return getattr(inner, "_sklearn_version", None)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A4/A6 model.joblib dosyaları bu kurulumda yükleniyor ve tahmin yapıyor mu?")
    ap.add_argument("--root", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--models", nargs="+")
    ap.add_argument("--rows", type=int, default=50)
    args = ap.parse_args(argv)

    paths = sorted(p for p in Path(args.root).glob("*/*/*/model.joblib") if not args.models or p.parent.name in args.models)
    if not paths:
        raise SystemExit(f"{args.root} altında model.joblib yok")
    print(f"kurulu scikit-learn {sklearn.__version__} | {len(paths)} model")
    rows, cache = [], {}
    for p in paths:
        ds = p.parent.parent.parent.name
        if ds not in cache:
            f = Path(args.data_root) / ds / "val.parquet"
            cache[ds] = pd.read_parquet(f).head(args.rows) if f.exists() else None
        r = {"dataset": ds, "run": p.parent.parent.name, "model": p.parent.name}
        try:
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                b = joblib.load(p)
            r["trained_sklearn"] = trained_version(p.parent, b["model"])
            r["load_warning"] = "; ".join(sorted({x.category.__name__ for x in w})) or ""
            val = cache[ds]
            if val is None:
                r["status"] = "val.parquet yok, sadece yükleme denendi"
            else:
                X = val.reindex(columns=b["features"])
                pred = b["model"].predict(b["preprocessor"].transform(X))
                if len(pred) != len(X):
                    raise RuntimeError("tahmin sayısı satır sayısıyla aynı değil")
                if hasattr(b["model"], "predict_proba"):
                    pr = np.asarray(b["model"].predict_proba(b["preprocessor"].transform(X)))
                    if not np.all(np.isfinite(pr)):
                        raise RuntimeError("predict_proba sonlu değil")
                r["status"] = "tamam"
        except Exception as e:
            r["status"] = f"HATA: {type(e).__name__}: {str(e)[:150]}"
        rows.append(r)
        print(f"  {r['status'][:4]:4s} {ds}/{r['run']}/{r['model']} (eğitim sklearn {r.get('trained_sklearn')}"
              f"{', uyarı ' + r['load_warning'] if r.get('load_warning') else ''})")
    df = pd.DataFrame(rows)
    bad = df[df["status"].str.startswith("HATA")]
    other = df["trained_sklearn"].fillna("?") != sklearn.__version__
    print(f"\n{len(df)} model: {len(df) - len(bad)} çalıştı, {len(bad)} hata; "
          f"{int(other.sum())} model farklı scikit-learn sürümüyle eğitilmiş "
          f"({', '.join(sorted(df.loc[other, 'trained_sklearn'].fillna('?').unique())) or '-'})")
    if len(bad):
        print("SONUÇ: HATA VAR. Hatalı modellerin A4 koşularını bu kurulumla --overwrite ile yeniden koş.")
        for _, x in bad.iterrows():
            print(f"  {x['dataset']}/{x['run']}/{x['model']}: {x['status']}")
        raise SystemExit(1)
    print("SONUÇ: HEPSİ ÇALIŞIYOR" + (" (sürüm farkı var ama tahminler çalışıyor)" if other.any() else ""))


if __name__ == "__main__":
    main()
