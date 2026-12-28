# Uzbek orthography and language identification

Repository: https://github.com/miruzdeu/uzbek-orthography-lid

Code, results and manuscript for **"One Law, Three Detectors: How Uzbek's 2026 Alphabet and Its Apostrophes Affect Off-the-Shelf Language Identification"** (draft, December 2026, not peer reviewed).

Uzbek's Latin alphabet changes on 22 April 2027: oʻ gʻ sh ch become ö ğ ş ç, letters shared with Turkish and Azerbaijani. This repository measures what three widely used language identifiers do when only the spelling of Uzbek text changes, and what repairs cost.

## Main results (FLORES-200 devtest, 1,012 sentences)

| Share labelled Uzbek | U+02BB oʻ | ASCII o' | 2026 alphabet |
|---|---:|---:|---:|
| fastText lid.176.ftz | 92.9% | 68.4% | 16.6% (most → Turkish) |
| CLD3 | 99.9% | 99.9% | 77.8% |
| CLD2 | 99.9% | 99.9% | 97.8% |

Undoing the reform before a second fastText query restores 92.9% recall but labels 2,475 of 23,731 real Turkish sentences (10.4%) as Uzbek. Adding CLD2 as a second opinion gives 97.9% with one Turkish error. Full tables: `results/`, paper: `manuscript/`.

All 2026-alphabet text is machine-converted. These numbers describe the letter changes, not natively written 2027 Uzbek.

## Reproduce

Needs Python 3.13, Node.js and about 1 GB of disk. No GPU.

```bash
pip install -r requirements.txt            # tokenizers is pinned to 0.22.1: 1.0 changed its API
bash source-code/fetch_data.sh             # every dataset and tokenizer at a fixed commit or version
cd source-code
python -m pytest -q tests                  # 19 tests of the spelling module
python exp0_audit.py                       # which apostrophe real text uses
python exp1_tokens.py                      # token counts, 12 tokenizers (about 2 min)
python exp2_lid.py && python exp2b_lid_checks.py   # language ID by spelling, letter ablation
python exp4_repair.py && python exp4b_length.py    # repairs vs. Turkish, length check
python exp3_sentiment.py                   # sentiment classifiers (about 10 min on 2 CPU cores)
python make_tables.py && python make_figure.py
cd ../manuscript && latexmk -pdf main.tex
```

`results/e1_token_cost_per_doc.csv` is not committed (380 KB); `exp1_tokens.py` writes it.

## Layout

| Folder | Contents |
|---|---|
| `source-code/` | `orthography.py` (spelling variants, tested), `data.py`, experiments `exp*.py`, table and figure scripts, `fetch_data.sh` |
| `results/` | every number in the paper, as CSV |
| `manuscript/` | LaTeX source, tables generated from `results/` |
| `literature-review/` | 30 hypotheses, literature review, novelty check |
| `references/` | BibTeX, each entry checked against its source page |
| `experiments/` | native-speaker check sheet (100 converted sentences) |
| `documentation/` | experiment log, independent reproduction report |
| `datasets/` | created by `fetch_data.sh`; nothing is redistributed here |

## Data and licences

Code: MIT. Datasets are downloaded from their sources and keep their own licences: FLORES-200 and its converted versions (Yoldoshxojayev, commit 2b58ba8) CC BY-SA 4.0; UD Turkish Kenet and BOUN CC BY-SA 4.0, PUD CC BY-SA 3.0; X-WMT (Turkic Interlingua); app reviews (Kuriyozov et al.); Uzbek parallel documents (Salaev et al., MIT).

## AI assistance

The experiments, code and much of the text were produced with substantial help from an AI assistant (Claude, Anthropic), under the author's direction. The author is a native Uzbek speaker and is responsible for the claims.
