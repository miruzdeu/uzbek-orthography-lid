# Experiment log (28 Dec 2026)

| ID | Script | Question | Status | Output |
|---|---|---|---|---|
| E0 | exp0_audit.py | Which character do real Uzbek texts use for the oʻ/gʻ mark? | done | results/e0_codepoint_audit.csv |
| E1 | exp1_tokens.py | Token cost by spelling, 12 tokenizers (replication) | done | results/e1_*.csv |
| E2 | exp2_lid.py | LID recall by spelling, 3/8/20-word windows | done | results/e2_*.csv |
| E2b | exp2b_lid_checks.py | Second domain (X-WMT), per-letter ablation, first repair test | done | results/e2b_*.csv |
| E3 | exp3_sentiment.py | Sentiment classifiers under spelling shift; augment vs normalise | done | results/e3_*.csv |
| E4 | exp4_repair.py | Repairs vs 23,731 Turkish + 61 Azerbaijani sentences; precision at 1:10, 1:100 | done | results/e4_*.csv |
| E4b | exp4b_length.py | Length-matched check (Uzbek cut to 5 and 10 words) | done | results/e4b_length.csv |
| V1 | (independent agent) | Reimplementation from a written spec, without reading the code | done | documentation/independent_check.md |
| N1 | — | Native-speaker check of 100 converted sentences | **not done: needs the author** | experiments/native_speaker_check.csv |
| G1 | — | GlotLID, OpenLID, lid.176.bin | **not done: Hugging Face and fbaipublicfiles blocked from this environment** | — |

## Bugs found and fixed along the way
- `tokenizers` 1.0.1 removed `Tokenizer.encode`/`encode_batch`; pinned 0.22.1 in a separate environment.
- `fast-langdetect` truncates input to 80 characters by default; E2 was rerun calling the fastText model directly. (20-word recall for U+02BB went from 83.4% to 94.8%.)
- gcld3 has no wheel for Python 3.13; CLD3 runs through the `cld3-asm` WebAssembly build instead.
- `exp4_repair.py` ran its whole experiment on import; restructured into `main()` so other scripts can reuse its data.
- The independent check found the repair also rewrites Turkish suffix apostrophes; the paper now states the repair as implemented and gives both counts.
- Our converter's 2026 output matches the published FLORES conversion for 924/1,012 sentences (apostrophes ignored); all inspected differences are foreign names.

## Data cleaning
- App reviews: exact and near-duplicate reviews (case, spaces, apostrophes ignored) removed; reviews appearing with both labels removed: 3,614 kept.
- Salaev et al. documents: 12 of 105 had unequal word counts across scripts and were excluded; 93 kept.
- UD treebanks: sentences under 5 words and exact duplicates removed.
