"""LaTeX tables for the manuscript, written straight from results/*.csv so no number is typed by hand."""
import os, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); rd = lambda f: pd.read_csv(f"{R}/results/{f}.csv"); O = f"{R}/manuscript/tables"; os.makedirs(O, exist_ok=True)
def w(n, head, rows, spec): open(f"{O}/{n}.tex", "w", encoding="utf8").write("\\begin{tabular}{%s}\n\\toprule\n%s \\\\\n\\midrule\n%s\n\\bottomrule\n\\end{tabular}\n" % (spec, " & ".join(head), "\n".join(" & ".join(map(str, r)) + " \\\\" for r in rows)))
p1 = lambda x: f"{100 * x:.1f}"
D = ["fastText lid.176.ftz", "CLD3", "CLD2"]; S = {"fastText lid.176.ftz": "fastText", "CLD3": "CLD3", "CLD2": "CLD2"}
a = rd("e0_codepoint_audit"); cps = ["U+02BB", "U+2018", "U+2019", "U+0027", "U+0060"]
w("audit", ["Source", "Marks"] + cps, [[s.replace("&", "\\&"), f"{g['count'].sum():,}"] + [p1(g[g.code_point == c].share.sum()) for c in cps] for s, g in a.groupby("source", sort=False)], "lrrrrrr")
e = rd("e2_lid_recall"); vs = ["lat_02BB", "lat_2018", "lat_2019", "lat_ascii", "lat_none", "reform_2026", "cyrillic"]
w("lid", ["Detector", "Words", "U+02BB", "U+2018", "U+2019", "ASCII", "no mark", "2026 law", "Cyrillic"], [[S[d], k] + [p1(e[(e.detector == d) & (e.words == k) & (e.variant == v)].recall.iloc[0]) for v in vs] for d in D for k in (3, 8, 20)], "lrrrrrrrr")
b = rd("e2b_ablation"); vv = ["lat_ascii", "g only", "ch only", "o only", "sh only", "sh+ch", "reform_2026"]
w("ablation", ["Detector", "Text", "none", "\\u g", "\\c c", "\\\"o", "\\c s", "\\c s+\\c c", "all four"], [[S[d], "literary" if m.startswith("lit") else "news"] + [p1(b[(b.detector == d) & (b.domain == m) & (b.variant == v)].recall.iloc[0]) for v in vv] for d in D for m in b.domain.unique()], "llrrrrrrr")
t = rd("e4_tradeoff"); nm = {"retry, ASCII mark": "respell, ASCII mark", "retry, U+02BB mark": "respell, U+02BB", "retry, ASCII + letter gate": "respell, ASCII, gate", "retry, U+02BB + letter gate": "respell, U+02BB, gate"}
rows = []
for _, r in t.iterrows(): rows.append([S.get(r.detector, r.detector.replace("small model, current spelling only", "small model").replace("small model + respelled Uzbek", "small model, augmented")), nm.get(r.repair, r.repair), p1(r.recall_2026), f"{int(r.turkish_fp):,}", f"{100 * r.fpr:.3f}", p1(r.precision_1to10), p1(r.precision_1to100)])
w("repair", ["Detector", "Repair", "Uzbek recall", "Turkish taken", "\\% of Turkish", "Prec.\\ 1:10", "Prec.\\ 1:100"], rows, "llrrrrr")
k = rd("e1_token_cost").pivot(index="label", columns="variant", values="ratio_vs_ascii"); tw = rd("e1_token_cost"); tw = tw[tw.variant == "lat_ascii"].set_index("label").tokens_per_word
w("tokens", ["Tokenizer", "Tokens/word, ASCII", "U+02BB", "2026 law", "Cyrillic"], [[l, f"{tw[l]:.2f}"] + [f"{k.loc[l, v]:.3f}" for v in ("lat_02BB", "reform_2026", "cyrillic")] for l in k.sort_values("cyrillic").index], "lrrrr")
if os.path.exists(f"{R}/results/e3_sentiment_summary.csv"):
    s = rd("e3_sentiment_summary"); c = ["raw", "lat_02BB", "lat_none", "reform_2026", "cyrillic"]
    w("sentiment", ["Model", "Fix", "as written", "U+02BB", "no mark", "2026 law", "Cyrillic"], [[m, f] + [p1(s[(s.model == m) & (s.fix == f) & (s.test == v)].macro_f1.iloc[0]) for v in c] for m in s.model.unique() for f in ("none", "augment", "normalise")], "llrrrrr")
