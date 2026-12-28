"""E4b: length check. Uzbek FLORES sentences are longer than the Turkish controls, so cut every Uzbek sentence
to the first k words and repeat the main measures (k = 5 and 10; Turkish median length is printed)."""
import os, numpy as np, pandas as pd
import exp2_common as C
from orthography import *
import exp4_repair as E                           # reuses its data, repairs and CLD2 labels
OUT = os.path.join(os.path.dirname(__file__), "..", "results")
tr = [t for k, v in E.SETS.items() if k.startswith("tr") for t in v]
print("median words: Uzbek FLORES", np.median([len(t.split()) for t in E.F["new"]]), "Turkish", np.median([len(t.split()) for t in tr]))
rows = []
for k in (5, 10, None):
    for sp in ("okina", "ascii", "new"):
        T = [" ".join(t.split()[:k]) if k else t for t in E.F[sp]]
        for dn, f in C.DET.items():
            a = E.is_uz(f(T)); rows.append(dict(words=k or "full", spelling=sp, detector=dn, repair="none", recall=a.mean()))
            if sp == "new":
                O = E.is_uz(f([E.back(t, "lat_02BB") for t in T])); g = np.array([E.no_tr(t) for t in T])
                rows.append(dict(words=k or "full", spelling=sp, detector=dn, repair="retry, U+02BB mark", recall=(a | O).mean()))
                if dn != "CLD2": rows.append(dict(words=k or "full", spelling=sp, detector=dn, repair="CLD2 second opinion", recall=(a | E.is_uz(C.DET["CLD2"](T))).mean()))
d = pd.DataFrame(rows); d.to_csv(f"{OUT}/e4b_length.csv", index=False)
print((100 * d.pivot_table(index=["detector", "spelling", "repair"], columns="words", values="recall", sort=False)).round(1).to_string())
