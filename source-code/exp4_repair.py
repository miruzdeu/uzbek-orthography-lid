"""E4: repairs for language ID on 2026-alphabet Uzbek, judged by BOTH recovered Uzbek and stolen Turkish/Azerbaijani.
Evaluation text (never used for training the small model): FLORES-200 devtest Uzbek, UD Turkish (PUD, Kenet, BOUN), UD Azerbaijani.
Training text for the small model: X-WMT news in ten languages."""
import glob, os, re, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import data, exp2_common as C
from data import RAW, read
from orthography import *
OUT = os.path.join(os.path.dirname(__file__), "..", "results")
ud = lambda p: [l[9:] for f in sorted(glob.glob(f"{RAW}/{p}/*.conllu")) for l in read(f).splitlines() if l.startswith("# text = ")]
long = lambda X, k=5: list(dict.fromkeys(t for t in X if len(t.split()) >= k))      # >=5 words, duplicates removed
F = {s: read(f"{RAW}/yold/data/parallel/flores_devtest/{f}.txt").splitlines() for s, f in dict(ascii="latin_ascii", okina="latin_okina", new="new2026").items()}
assert len({len(v) for v in F.values()}) == 1
SETS = {"uz 2026 (FLORES)": F["new"], "uz ASCII (FLORES)": F["ascii"], "uz U+02BB (FLORES)": F["okina"],
        "tr PUD": long(ud("UD_Turkish-PUD")), "tr Kenet": long(ud("UD_Turkish-Kenet")), "tr BOUN": long(ud("UD_Turkish-BOUN")), "az TueCL": long(ud("UD_Azerbaijani-TueCL"))}
if __name__ == "__main__":
    print({k: len(v) for k, v in SETS.items()}, "same converter output as ours:", np.mean([to_variant(a, "reform_2026") == b for a, b in zip(F["okina"], F["new"])]))
back = lambda t, v: to_variant(new_to_canon(t), v)
no_tr = lambda t: not re.search("[üıəÜİƏ]", t)        # letters absent from the Uzbek alphabet
is_uz = lambda p: np.array([q.split("-")[0] == "uz" for q in p])

def main():
    # small character n-gram identifier: same model, with and without respelled Uzbek in training
    LANG = ["uz", "tr", "az", "kk", "ky", "ba", "kaa", "sah", "ru", "en"]
    def corpus(l):
        if l == "uz": return [u for _, u in data.xwmt("en", "uz")]
        return [a for a, _ in data.xwmt(l, "uz")]
    X, y = [], []
    for l in LANG: q = corpus(l); X += q; y += [l] * len(q)
    def fit(aug):
        A, b = list(X), list(y)
        if aug:
            for v in ("lat_ascii", "lat_02BB", "reform_2026"):
                q = [to_variant(t, v) for t, l in zip(X, y) if l == "uz"]; A += q; b += ["uz"] * len(q)
        v = TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 4), sublinear_tf=True, min_df=2, lowercase=True)
        m = LogisticRegression(C=10, max_iter=3000, class_weight="balanced").fit(v.fit_transform(A), b)
        return lambda x: list(m.predict(v.transform(x)))
    small = {"small model, current spelling only": fit(False), "small model + respelled Uzbek": fit(True)}
    cld2 = {k: is_uz(C.DET["CLD2"](v)) for k, v in SETS.items()}
    rows = []
    def add(det, how, s, ok):
        k, n = int(ok.sum()), len(ok); z = 1.96; p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
        rows.append(dict(detector=det, repair=how, text=s, n=n, called_uz=k, share=p, ci_lo=c - h, ci_hi=c + h))
    for s, T in SETS.items():
        gate = np.array([no_tr(t) for t in T])
        for dn, f in C.DET.items():
            a = is_uz(f(T)); A = is_uz(f([back(t, "lat_ascii") for t in T])); O = is_uz(f([back(t, "lat_02BB") for t in T]))
            add(dn, "none", s, a); add(dn, "retry, ASCII mark", s, a | A); add(dn, "retry, U+02BB mark", s, a | O)
            add(dn, "retry, ASCII + letter gate", s, a | (A & gate)); add(dn, "retry, U+02BB + letter gate", s, a | (O & gate))
            if dn != "CLD2": add(dn, "CLD2 second opinion", s, a | cld2[s])
        for dn, f in small.items(): add(dn, "none", s, is_uz(f(T)))
    d = pd.DataFrame(rows); d.to_csv(f"{OUT}/e4_repair.csv", index=False)
    pv = d.pivot_table(index=["detector", "repair"], columns="text", values="share", sort=False); print((100 * pv).round(2).to_string())
    # pooled Turkish false positives -> precision if Turkish outnumbers Uzbek R to 1
    tr = d[d.text.str.startswith("tr")].groupby(["detector", "repair"], sort=False)[["called_uz", "n"]].sum(); tr["fpr"] = tr.called_uz / tr.n
    rec = d[d.text == "uz 2026 (FLORES)"].set_index(["detector", "repair"]).share
    out = pd.DataFrame({"recall_2026": rec, "turkish_fp": tr.called_uz, "turkish_n": tr.n, "fpr": tr.fpr})
    for R in (1, 10, 100): out[f"precision_1to{R}"] = out.recall_2026 / (out.recall_2026 + R * out.fpr).replace(0, np.nan)
    out.to_csv(f"{OUT}/e4_tradeoff.csv"); print(out.round(4).to_string())

if __name__ == "__main__":
    main()
