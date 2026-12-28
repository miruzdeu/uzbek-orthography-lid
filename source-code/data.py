"""Data loaders. RAW points at the folder made by fetch_data.sh."""
import glob, os, random, re
RAW = os.environ.get("UZ_RAW", os.path.join(os.path.dirname(__file__), "..", "datasets", "raw"))

def read(p): return open(p, encoding="utf8", errors="replace").read()

def triples():
    """Salaev et al. test documents where all three scripts have equal word counts."""
    out = {}
    for i in range(1, 107):
        try: d = {s: read(f"{RAW}/UzTransliterator/test/{i}_{s}.txt") for s in ("cyr", "lat", "nlt")}
        except FileNotFoundError: continue
        if len({len(t.split()) for t in d.values()}) == 1: out[i] = d
    return out

def windows(k, per_doc, seed=0):
    """Parallel k-word snippets at the same offsets in each script. -> [(doc, {script: text})]"""
    rng = random.Random(seed); out = []
    for i, d in triples().items():
        w = {s: t.split() for s, t in d.items()}
        starts = list(range(0, len(w["lat"]) - k, k)); rng.shuffle(starts)
        for a in starts[:per_doc]:
            out.append((i, {s: " ".join(x[a:a + k]) for s, x in w.items()}))
    return out

def xwmt(a="en", b="uz"):
    p = f"{RAW}/til-mt/xwmt/t/test/{a}-{b}/{a}-{b}."
    A, B = read(p + a + ".txt").splitlines(), read(p + b + ".txt").splitlines()
    return [(x.strip(), y.strip()) for x, y in zip(A, B) if x.strip() and y.strip()]

def reviews():
    """Manually annotated native app reviews, exact duplicates (case/space/apostrophe-insensitive) removed."""
    from orthography import to_variant
    X, y, seen, clash = [], [], {}, set()
    for lab, f in ((1, "UZ_positive"), (0, "UZ_negative")):
        for line in read(f"{RAW}/uzbek-sentiment-analysis/Datasets/{f}.txt").splitlines():
            t = line.strip(); k = re.sub(r"\W+", " ", to_variant(t, "lat_none").lower()).strip()
            if not k: continue
            if k in seen:
                if seen[k] != lab: clash.add(k)
                continue
            seen[k] = lab; X.append(t); y.append(lab)
    keep = [i for i, t in enumerate(X) if re.sub(r"\W+", " ", to_variant(t, "lat_none").lower()).strip() not in clash]
    return [X[i] for i in keep], [y[i] for i in keep]
