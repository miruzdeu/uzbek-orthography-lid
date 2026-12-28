"""E3: a sentiment classifier trained on today's web Latin, tested on the same reviews respelled.
Two fixes compared: normalise input, or augment training with respelled copies."""
import os, sys, time, numpy as np, pandas as pd, torch, torch.nn as nn
from sklearn.model_selection import StratifiedKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
import data, tokenizers_zoo as Z
from orthography import *
from UzTransliterator import UzTransliterator as U
torch.set_num_threads(2)
OUT = os.path.join(os.path.dirname(__file__), "..", "results"); SEEDS = 3 ; FOLDS = 5
tr = U.UzTransliterator() if hasattr(U, "UzTransliterator") else U()
X, y = data.reviews(); y = np.array(y); print("n", len(X), "positive", y.mean())
def spell(t, v): return tr.transliterate(to_variant(t, "lat_2018"), from_="lat", to="cyr") if v == "cyrillic" else to_variant(t, v)
VAR = ["lat_ascii", "lat_2018", "lat_02BB", "lat_none", "reform_2026", "cyrillic"]
S = {"raw": X, **{v: [spell(t, v) for t in X] for v in VAR}}
S = {k: np.array(v, dtype=object) for k, v in S.items()}
N = {k: np.array([normalise(t, tr) for t in v], dtype=object) for k, v in S.items()}
gpt = Z.load()[0]["gpt4o"]

class LR:
    def __init__(s, vec): s.v = vec
    def fit(s, x, y, seed): s.m = LogisticRegression(C=4, max_iter=2000).fit(s.v.fit_transform(x), y); return s
    def predict(s, x): return s.m.predict(s.v.transform(x))
def word(): return LR(TfidfVectorizer(token_pattern=rf"[^\W\d_]+(?:[{re.escape(APOS)}][^\W\d_]+)*[ʻ]?", sublinear_tf=True))
def char(): return LR(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2))
def llmbpe(): return LR(TfidfVectorizer(analyzer=lambda t: gpt.encode(t.lower(), add_special_tokens=False).ids, sublinear_tf=True))

class CNN(nn.Module):
    """Character CNN trained from scratch (PyTorch)."""
    def __init__(s, n, d=48, h=96):
        super().__init__(); s.e = nn.Embedding(n, d, padding_idx=0)
        s.c = nn.ModuleList(nn.Conv1d(d, h, k, padding=k // 2) for k in (3, 5, 7)); s.o = nn.Sequential(nn.Dropout(.4), nn.Linear(3 * h, 2))
    def forward(s, x):
        z = s.e(x).transpose(1, 2); return s.o(torch.cat([torch.relu(c(z)).amax(2) for c in s.c], 1))
class CharCNN:
    L = 200
    def ids(s, x):
        a = np.zeros((len(x), s.L), int)
        for i, t in enumerate(x):
            q = [s.V.get(c, 1) for c in t.lower()[:s.L]]; a[i, :len(q)] = q
        return torch.tensor(a)
    def fit(s, x, y, seed):
        torch.manual_seed(seed); g = np.random.default_rng(seed)
        s.V = {c: i + 2 for i, c in enumerate(sorted({c for t in x for c in t.lower()}))}
        A, Y = s.ids(x), torch.tensor(y); s.m = CNN(len(s.V) + 2); o = torch.optim.AdamW(s.m.parameters(), 2e-3, weight_decay=1e-2)
        steps = 6 * int(np.ceil(BASE_N / 64))      # same number of updates with or without augmentation
        s.m.train(); perm = []
        for _ in range(steps):
            if len(perm) < 64: perm = list(g.permutation(len(x)))
            b, perm = perm[:64], perm[64:]
            o.zero_grad(); nn.functional.cross_entropy(s.m(A[b]), Y[b]).backward(); o.step()
        return s
    def predict(s, x):
        s.m.eval()
        with torch.no_grad(): return torch.cat([s.m(q) for q in s.ids(x).split(512)]).argmax(1).numpy()
MODELS = {"word TF-IDF + LR": word, "char TF-IDF + LR": char, "GPT-4o BPE + LR": llmbpe, "char CNN": CharCNN}
rows, keep, t0 = [], [], time.time()
for seed in range(SEEDS):
    for f, (a, b) in enumerate(StratifiedKFold(FOLDS, shuffle=True, random_state=seed).split(X, y)):
        BASE_N = len(a)
        # augmentation: every training review as written + one respelling chosen at random
        g = np.random.default_rng(100 * seed + f); pick = g.choice(VAR, len(a))
        aug = np.concatenate([S["raw"][a], np.array([S[v][i] for v, i in zip(pick, a)], dtype=object)]); yaug = np.concatenate([y[a], y[a]])
        for name, mk in MODELS.items():
            fits = {"none": mk().fit(S["raw"][a], y[a], seed), "augment": mk().fit(aug, yaug, seed), "normalise": mk().fit(N["raw"][a], y[a], seed)}
            for fix, m in fits.items():
                for v in S:
                    p = m.predict((N if fix == "normalise" else S)[v][b])
                    rows.append(dict(seed=seed, fold=f, model=name, fix=fix, test=v, macro_f1=f1_score(y[b], p, average="macro"), acc=(p == y[b]).mean()))
                    keep += [(seed, name, fix, v, int(i), int(q)) for i, q in zip(b, p)]
        print(seed, f, round(time.time() - t0), flush=True)
d = pd.DataFrame(rows); d.to_csv(f"{OUT}/e3_sentiment_folds.csv", index=False)
P = pd.DataFrame(keep, columns="seed model fix test i pred".split())
P["ok"] = P.pred == y[P.i]
# paired bootstrap over reviews (3 seeds averaged per review) for accuracy change vs same model on raw text
rng = np.random.default_rng(0); B = rng.integers(0, len(y), (4000, len(y))); out = []
M = P.groupby(["model", "fix", "test", "i"]).ok.mean().unstack("i")
F = d.groupby(["model", "fix", "test"]).macro_f1.agg(["mean", "std"])
for (m, fx, t), r in M.iterrows():
    e = r.values - M.loc[(m, "none", "raw")].values; q = e[B].mean(1)
    out.append(dict(model=m, fix=fx, test=t, macro_f1=F.loc[(m, fx, t), "mean"], sd_folds=F.loc[(m, fx, t), "std"], acc=r.mean(), acc_change=e.mean(), ci_lo=np.percentile(q, 2.5), ci_hi=np.percentile(q, 97.5)))
o = pd.DataFrame(out); o.to_csv(f"{OUT}/e3_sentiment_summary.csv", index=False)
print(o.pivot(index=["model", "fix"], columns="test", values="macro_f1")[["raw"] + VAR].round(3).to_string())
print(o.pivot(index=["model", "fix"], columns="test", values="acc_change")[["raw"] + VAR].round(3).to_string())
