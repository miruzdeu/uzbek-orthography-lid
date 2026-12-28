"""Figure 1 of the paper, from results/e4_repair.csv and e4_tradeoff.csv."""
import os, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def draw(style=lambda **k: None, letter=lambda *a, **k: None):
    style(sizes=(9, 8, 7))
    d = pd.read_csv(f"{R}/results/e4_repair.csv"); t = pd.read_csv(f"{R}/results/e4_tradeoff.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 3.1), gridspec_kw=dict(width_ratios=[1, 1.25]), layout="constrained")
    sp = [("uz U+02BB (FLORES)", "official o\u02bb\n(U+02BB)"), ("uz ASCII (FLORES)", "typed o'\n(ASCII)"), ("uz 2026 (FLORES)", "2026 law\n\u00f6 \u011f \u015f \u00e7")]
    for det, c, m, lab, dx in (("CLD2", "#0072B2", "s", "CLD2", -.09), ("CLD3", "#7A7A7A", "^", "CLD3", 0), ("fastText lid.176.ftz", "#C44E00", "o", "fastText", .09)):
        q = d[(d.detector == det) & (d.repair == "none")].set_index("text").loc[[s for s, _ in sp]]
        x = [i + dx for i in range(3)]; y = 100 * q.share
        a.errorbar(x, y, yerr=[y - 100 * q.ci_lo, 100 * q.ci_hi - y], color=c, marker=m, ms=5, lw=1.4, capsize=2, label=lab)
    a.set_xticks(range(3), [l for _, l in sp]); a.set_ylim(0, 104); a.set_xlim(-.35, 2.35); a.set_yticks(range(0, 101, 20))
    a.set_ylabel("Uzbek sentences recognised (%)"); a.legend(loc="lower left", frameon=False); letter(a, "a")
    q = t[t.detector == "fastText lid.176.ftz"].set_index("repair"); q["x"] = 1e4 * q.fpr; q["y"] = 100 * q.recall_2026
    names = {"none": ("no repair", (8, -2), "left"), "retry, ASCII mark": ("respell with '", (8, -2), "left"), "retry, U+02BB mark": ("respell with\nofficial \u02bb", (0, 7), "center"),
             "retry, U+02BB + letter gate": ("same, skip if\n\u00fc or \u0131 present", (0, -24), "center"), "CLD2 second opinion": ("ask CLD2 as well", (9, -4), "left")}
    for k, (lab, off, ha) in names.items():
        best = k.startswith("CLD2"); b.plot(q.x[k], q.y[k], "D" if best else "o", ms=7 if best else 6, color="#0072B2" if best else "#C44E00", clip_on=False)
        b.annotate(lab, (q.x[k], q.y[k]), xytext=off, textcoords="offset points", ha=ha, fontsize=8)
    b.set_xscale("symlog", linthresh=1, linscale=.5); b.set_xlim(-.25, 4000); b.set_ylim(0, 104); b.set_yticks(range(0, 101, 20))
    b.set_xticks([0, 1, 10, 100, 1000], ["0", "1", "10", "100", "1k"]); b.set_xlabel("Turkish sentences wrongly called Uzbek (per 10k)"); b.set_ylabel("2026-alphabet Uzbek recovered (%)"); letter(b, "b")
    return fig
if __name__ == "__main__":
    f = draw(); f.savefig(f"{R}/visualizations/fig1_lid.png", dpi=300); f.savefig(f"{R}/manuscript/fig1_lid.png", dpi=300)
