"""E2: do off-the-shelf language identifiers still call the text Uzbek when only the spelling changes?"""
import os, numpy as np, pandas as pd
import data
from orthography import *
OUT = os.path.join(os.path.dirname(__file__), "..", "results"); B = 2000
from exp2_common import DET
rows, conf = [], []
rng = np.random.default_rng(0)
for k, per in ((3, 25), (8, 25), (20, 20)):
    W = data.windows(k, per); docs = np.array([d for d, _ in W]); u = np.unique(docs)
    X = {"cyrillic": [w["cyr"] for _, w in W]}
    for v in list(LAT_VARIANTS) + ["reform_2026", "draft_macron"]: X[v] = [to_variant(w["lat"], v) for _, w in W]
    for dn, f in DET.items():
        ref = None
        for v, xs in X.items():
            pred = f(xs); ok = np.array([p.split("-")[0] == "uz" for p in pred], float)
            s = np.array([ok[docs == d].sum() for d in u]); n = np.array([(docs == d).sum() for d in u])
            b = rng.integers(0, len(u), (B, len(u))); r = s[b].sum(1) / n[b].sum(1)
            rows.append(dict(detector=dn, words=k, variant=v, n=len(xs), recall=ok.mean(), ci_lo=np.percentile(r, 2.5), ci_hi=np.percentile(r, 97.5)))
            for lab, c in pd.Series(pred).value_counts().head(5).items(): conf.append(dict(detector=dn, words=k, variant=v, predicted=lab, share=c / len(xs)))
d = pd.DataFrame(rows); d.to_csv(f"{OUT}/e2_lid_recall.csv", index=False)
c = pd.DataFrame(conf); c.to_csv(f"{OUT}/e2_lid_confusions.csv", index=False)
print(d.pivot_table(index=["detector", "words"], columns="variant", values="recall").round(3).to_string()); print(d.groupby("words").n.first())
print(c[(c.words == 8) & c.variant.isin(["lat_ascii", "reform_2026", "lat_02BB"])].round(3).to_string())
