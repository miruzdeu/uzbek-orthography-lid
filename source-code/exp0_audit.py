"""E0: which character do Uzbek Latin texts really use for the mark in oʻ and gʻ?"""
import glob, os, re, unicodedata, collections, pandas as pd
import data; from data import RAW, read
from orthography import APOS
OUT = os.path.join(os.path.dirname(__file__), "..", "results")
conllu = lambda p: "\n".join(l[9:] for f in glob.glob(f"{RAW}/{p}/*.conllu") for l in read(f).splitlines() if l.startswith("# text = "))
SRC = {"App reviews (native)": "\n".join(data.reviews()[0]),
       "News translations (X-WMT)": "\n".join(u for _, u in data.xwmt()),
       "Literary/news docs (Salaev et al.)": "\n".join(read(f) for f in glob.glob(f"{RAW}/UzTransliterator/test/*_lat.txt")),
       "UD Uzbek-UT": conllu("UD_Uzbek-UT"), "UD Uzbek-UzUDT": conllu("UD_Uzbek-UzUDT"), "UD Uzbek-TueCL": conllu("UD_Uzbek-TueCL"),
       "UDHR (nltk udhr2)": read(glob.glob(f"{RAW}/udhr2/**/uzn_latn.txt", recursive=True)[0])}
rows = []
for s, t in SRC.items():
    c = collections.Counter(re.findall(rf"(?<=[oOgG])[{APOS}]", t)); n = sum(c.values())
    for ch, k in c.most_common(): rows.append(dict(source=s, words=len(t.split()), code_point=f"U+{ord(ch):04X}", name=unicodedata.name(ch), category=unicodedata.category(ch), count=k, share=k / n))
d = pd.DataFrame(rows); d.to_csv(f"{OUT}/e0_codepoint_audit.csv", index=False)
print(d.pivot_table(index="source", columns="code_point", values="share", fill_value=0, sort=False).round(3).to_string()); print(d.groupby("source", sort=False)["count"].sum())
