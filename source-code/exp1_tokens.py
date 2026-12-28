"""E1: token cost of one text in different Uzbek orthographies; E1b: where the apostrophe letter is split."""
import json, os, re, numpy as np, pandas as pd
import data, tokenizers_zoo as Z
from orthography import *
OUT = os.path.join(os.path.dirname(__file__), "..", "results"); B = 5000
rng = np.random.default_rng(0)
toks, dup = Z.load(); print("tokenizers", list(toks), "duplicates dropped", dup)
T = data.triples(); ids = list(T)
V = {"cyrillic": [T[i]["cyr"] for i in ids], "released_new_latin": [T[i]["nlt"] for i in ids]}
for v in list(LAT_VARIANTS) + list(REFORMS): V[v] = [to_variant(T[i]["lat"], v) for i in ids]
REF = "lat_ascii"; words = np.array([len(T[i]["lat"].split()) for i in ids])
rows, per = [], []
boot = rng.integers(0, len(ids), (B, len(ids)))
for n, t in toks.items():
    C = {v: np.array(Z.count(t, x)) for v, x in V.items()}
    for v, c in C.items():
        r = c[boot].sum(1) / C[REF][boot].sum(1); lo, hi = np.percentile(r, [2.5, 97.5])
        rows.append(dict(tokenizer=n, label=Z.LABEL[n], variant=v, tokens=int(c.sum()), tokens_per_word=c.sum() / words.sum(),
                         ratio_vs_ascii=c.sum() / C[REF].sum(), ci_lo=lo, ci_hi=hi))
        per += [dict(tokenizer=n, variant=v, doc=i, words=int(w), tokens=int(k)) for i, w, k in zip(ids, words, c)]
df = pd.DataFrame(rows); df.to_csv(f"{OUT}/e1_token_cost.csv", index=False)
pd.DataFrame(per).to_csv(f"{OUT}/e1_token_cost_per_doc.csv", index=False)
print(df.pivot(index="label", columns="variant", values="ratio_vs_ascii").round(3).to_string())
print(df[df.variant == REF][["label", "tokens_per_word"]].round(2).to_string())

# E1b mechanism: words holding oʻ/gʻ; is there a token boundary between base letter and mark?
wl = pd.Series(re.findall(r"[^\W\d_ʻʼ]*[oOgG]ʻ[^\W\d_]*", canon(" ".join(T[i]["lat"] for i in ids)))).value_counts()
rows = []
for n, t in toks.items():
    for v in [x for x in LAT_VARIANTS if x != "lat_none"]:
        mark = LAT_VARIANTS[v][0]; split = tot = tk = byt = 0
        for w, k in wl.items():
            s = "va " + to_variant(w, v); e = t.encode(s, add_special_tokens=False)
            m = re.search("(?<=[oOgG])" + re.escape(mark), s).start()
            # boundary if no single token covers both characters m-1 and m
            joined = any(a <= m - 1 and b >= m + 1 for a, b in e.offsets)
            split += k * (not joined); tot += k
            tk += k * sum(b > 3 for a, b in e.offsets)
        rows.append(dict(tokenizer=n, label=Z.LABEL[n], variant=v, marked_words=int(tot), pct_split_before_mark=100 * split / tot, tokens_per_marked_word=tk / tot))
m = pd.DataFrame(rows); m.to_csv(f"{OUT}/e1b_split_mechanism.csv", index=False)
print("share of words with a marked letter", wl.sum() / words.sum())
print(m.pivot(index="label", columns="variant", values="pct_split_before_mark").round(1).to_string())
print(m.pivot(index="label", columns="variant", values="tokens_per_marked_word").round(2).to_string())

# E1c: parity with English on X-WMT, and E1d: what a one-line normaliser saves on text as really written
from UzTransliterator import UzTransliterator as U
tr = U.UzTransliterator() if hasattr(U, "UzTransliterator") else U()
P = data.xwmt(); en, uz = zip(*P)
cy = [tr.transliterate(to_variant(u, "lat_2018"), from_="lat", to="cyr") for u in uz]
S = {"news (X-WMT)": uz, "literary (Salaev)": [T[i]["lat"] for i in ids], "app reviews": data.reviews()[0]}
rows, sav = [], []
b = rng.integers(0, len(P), (B, len(P)))
for n, t in toks.items():
    E = np.array(Z.count(t, en))
    for v, x in [("raw (U+2019)", uz), ("lat_ascii", [to_variant(u, "lat_ascii") for u in uz]), ("lat_02BB", [to_variant(u, "lat_02BB") for u in uz]), ("reform_2026", [to_variant(u, "reform_2026") for u in uz]), ("cyrillic (tool)", cy)]:
        c = np.array(Z.count(t, x)); r = c[b].sum(1) / E[b].sum(1)
        rows.append(dict(tokenizer=n, label=Z.LABEL[n], variant=v, ratio_vs_english=c.sum() / E.sum(), ci_lo=np.percentile(r, 2.5), ci_hi=np.percentile(r, 97.5)))
    for s, x in S.items():
        raw = sum(Z.count(t, x))
        for v in ("lat_ascii", "lat_2018", "lat_2019", "lat_02BB"):
            k = sum(Z.count(t, [to_variant(u, v) for u in x])); sav.append(dict(tokenizer=n, label=Z.LABEL[n], source=s, target=v, raw_tokens=raw, norm_tokens=k, saving_pct=100 * (1 - k / raw)))
e = pd.DataFrame(rows); e.to_csv(f"{OUT}/e1c_english_parity.csv", index=False)
print(e.pivot(index="label", columns="variant", values="ratio_vs_english").round(2).to_string())
s = pd.DataFrame(sav); s.to_csv(f"{OUT}/e1d_normaliser_saving.csv", index=False)
print(s[s.target == "lat_ascii"].pivot(index="label", columns="source", values="saving_pct").round(1).to_string())
