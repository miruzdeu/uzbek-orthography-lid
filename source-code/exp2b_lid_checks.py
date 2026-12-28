"""E2b: stress tests of the language-ID finding.
 (1) second domain (X-WMT news), (2) raw fastText model without the wrapper, (3) one-letter ablation,
 (4) a respell-and-retry repair, with its false alarms measured on eight other languages."""
import glob, os, numpy as np, pandas as pd, site
import data, exp2_common as C
from orthography import *
OUT = os.path.join(os.path.dirname(__file__), "..", "results"); B = 4000; rng = np.random.default_rng(1)
PARTS = {"o only": ("oʻ", "ö"), "g only": ("gʻ", "ğ"), "sh only": ("sh", "ş"), "ch only": ("ch", "ç")}
def part(t, names):
    c = canon(t)
    for n in names:
        a, b = PARTS[n]
        c = c.replace(a, b).replace(a.capitalize(), b.upper()).replace(a.upper(), b.upper())
    return c.replace("ʻ", "'").replace("ʼ", "'")
def ci(x):
    b = x[rng.integers(0, len(x), (B, len(x)))].mean(1); return np.percentile(b, [2.5, 97.5])
isuz = lambda p: np.array([q.split("-")[0] == "uz" for q in p], float)

W = data.windows(20, 20, seed=1); docs = np.array([d for d, _ in W]); lit = [w["lat"] for _, w in W]
news = [u for _, u in data.xwmt()]
rows = []
for dom, X in (("literary, 20 words", lit), ("news sentences (X-WMT)", news)):
    V = {"lat_ascii": [to_variant(t, "lat_ascii") for t in X], "reform_2026": [to_variant(t, "reform_2026") for t in X],
         **{k: [part(t, [k]) for t in X] for k in PARTS}, "sh+ch": [part(t, ["sh only", "ch only"]) for t in X], "o+g": [part(t, ["o only", "g only"]) for t in X]}
    for dn, f in C.DET.items():
        for v, x in V.items():
            ok = isuz(f(x))
            if dom.startswith("lit"):
                u = np.unique(docs); s = np.array([ok[docs == d].sum() for d in u]); n = np.array([(docs == d).sum() for d in u]); b = rng.integers(0, len(u), (B, len(u))); lo, hi = np.percentile(s[b].sum(1) / n[b].sum(1), [2.5, 97.5])
            else: lo, hi = ci(ok)
            rows.append(dict(domain=dom, detector=dn, variant=v, n=len(x), recall=ok.mean(), ci_lo=lo, ci_hi=hi))
d = pd.DataFrame(rows); d.to_csv(f"{OUT}/e2b_ablation.csv", index=False)
print(d.pivot_table(index=["domain", "detector"], columns="variant", values="recall", sort=False).round(3).to_string())

# repair: if the label is not uz, undo the reform letters and ask again; accept only if the retry says uz
def retry(f, x, gate=None):
    p = f(x); q = f([to_variant(new_to_canon(t), "lat_ascii") for t in x])
    return [b if b.split("-")[0] == "uz" and (gate is None or gate(t)) else a for a, b, t in zip(p, q, x)]
VOW = set("öüıİÜ")                        # ü and dotless ı never occur in Uzbek but are common in Turkish/Azerbaijani
gate = lambda t: not any(c in "üıəÜİƏ" for c in t)
rows = []
other = {l: [a for a, _ in data.xwmt(l, "uz")] for l in ("tr", "az", "kk", "ky", "ba", "kaa", "ru", "en")}
for dn, f in C.DET.items():
    for lang, X in {"uz reform_2026": [to_variant(t, "reform_2026") for t in news], "uz lat_ascii": [to_variant(t, "lat_ascii") for t in news], **other}.items():
        for how, p in (("detector alone", f(X)), ("retry", retry(f, X)), ("retry + letter gate", retry(f, X, gate))):
            rows.append(dict(detector=dn, text=lang, method=how, n=len(X), share_called_uz=isuz(p).mean()))
r = pd.DataFrame(rows); r.to_csv(f"{OUT}/e2b_repair.csv", index=False)
print(r.pivot_table(index=["detector", "method"], columns="text", values="share_called_uz", sort=False).round(3).to_string())
p = pd.Series(C.DET["fastText lid.176.ftz"]([to_variant(t, "reform_2026") for t in news])).value_counts(normalize=True).head(5); print(p.round(3).to_dict())
