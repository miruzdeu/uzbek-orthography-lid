# Thirty hypotheses for a two-core CPU project

**Resources assumed:** 2 CPU cores, no GPU, no Hugging Face; PyPI, npm and GitHub reachable. Researcher: undergraduate, native Uzbek speaker, reads Latin and Cyrillic.

**Evidence column. Read this first.**
- **S** = prior work was searched for in this review and the named source was opened.
- **S\*** = touched by a search, but only at the level of titles or abstracts.
- **B** = judged from background knowledge only. No search was run. The "gap" is a guess and must be checked before any work starts.

Scores run from 1 (poor) to 5 (good): **G** gap, **T** testable, **C** fits the compute, **M** meaningful. The total is out of 20. Bib keys refer to `../references/references.bib`.

| # | Area | Hypothesis | Known prior work | Remaining gap | Ev. | G | T | C | M | Sum | Verdict |
|---|---|---|---|---|---|--:|--:|--:|--:|--:|---|
| 1 | NLP | Widely used language identifiers mislabel Uzbek in the 2026 alphabet, mostly as Turkic relatives, and simple repairs trade Uzbek recall for Turkish false positives | `tichy2026chalis`, `hakimov2026turkicnlp`, `benton2025` | No test by Uzbek spelling or of this reform found | S | 5 | 5 | 5 | 5 | 20 | **Select** |
| 2 | NLP | On real Uzbek reviews, n-gram sentiment classifiers lose accuracy when test spelling differs from training, and augmentation recovers more than normalisation when the test spelling is mixed | `rajabov2026`, `yoldoshxojayev2026`, `kuriyozov2022sentiment` | Sentiment, noisy text, apostrophes, cheap models | S | 3 | 5 | 5 | 3 | 16 | Top 3; supporting study |
| 3 | NLP | Open-source converters to the 2026 alphabet disagree on a measurable share of words, concentrated in s+h sequences, loanwords and names | `salaev2022`, `yoldoshxojayev2026`, `abdullayev2026` | No independent cross-tool comparison found | S | 4 | 5 | 5 | 4 | 18 | Top 3; needed as a check for 1 |
| 4 | NLP | Uzbek token counts vary by spelling across production tokenizers | `yoldoshxojayev2026`, `qodiraliyev2026`, `rozimatov2026`, `ibadullaev2026` | None worth claiming | S | 1 | 5 | 4 | 3 | 13 | Reject as novelty; replicate only |
| 5 | NLP | The 2026 alphabet lowers LLM reading accuracy | `yoldoshxojayev2026`, `norbaev2026uzblimp`, `abdullayev2026` | More models only | S | 1 | 4 | 1 | 4 | 10 | Reject |
| 6 | NLP | Byte-level post-correction repairs mixed Cyrillic/Latin look-alikes in Uzbek OCR | Ochilov et al. 2026 ([arXiv](https://arxiv.org/abs/2611.13609)) | Other document types | S | 2 | 4 | 2 | 3 | 11 | Reject |
| 7 | NLP | Lexical search (BM25) fails across Uzbek spellings, and a shared search key restores it | `chari2025` for other languages; Uzbek embedder reports ([arXiv](https://arxiv.org/abs/2612.01794)) | Cross-spelling Uzbek lexical retrieval | S\* | 3 | 5 | 5 | 3 | 16 | Backup; result is predictable |
| 8 | NLP | Script unification of Turkic languages improves cross-lingual tagging | `zhang2026scriptunif` | Subword models | S | 2 | 4 | 2 | 3 | 11 | Reject |
| 9 | NLP | A tiny unigram-tokenizer identifier separates Uzbek from relatives in all spellings with few examples | `meister2026unilid` | This language set and reform | S\* | 3 | 5 | 5 | 4 | 17 | Merge into 1 as a baseline |
| 10 | NLP | Published Uzbek sentiment scores are inflated by duplicate reviews across splits | `kuriyozov2022sentiment`, `matlatipov2022`; exact duplicates found in the public files | Size of the inflation | S\* | 4 | 5 | 5 | 3 | 17 | Merge into 2 as a control |
| 11 | NLP | Compression distance (gzip) with nearest neighbours matches n-gram models on Uzbek news topics | Contested gzip classification papers | Uzbek only | B | 2 | 5 | 4 | 2 | 13 | Reject |
| 12 | NLP | A rule-based suffix splitter improves small-data Uzbek classification more than BPE | Stemming work in `matlatipov2022` | Small-data regime | B | 3 | 4 | 5 | 3 | 15 | Backup |
| 13 | Efficient DL | Dynamic int8 quantisation harms minority-class recall more than overall accuracy in small networks | Compression-and-fairness literature | Tiny CPU models | B | 2 | 5 | 4 | 3 | 14 | Reject |
| 14 | Efficient DL | On two cores, early exit saves less wall time than operation counts predict | Many early-exit papers | Two-core setting | B | 2 | 5 | 4 | 2 | 13 | Reject |
| 15 | Efficient DL | Hashed n-gram size, not depth, sets the accuracy-energy limit for short-text models | fastText-type studies | Energy on small CPUs | B | 2 | 4 | 4 | 2 | 12 | Reject |
| 16 | Efficient DL | Seed variance in small-data pruning studies exceeds the reported gains | Reproducibility critiques | Small CPU models | B | 3 | 4 | 3 | 3 | 13 | Backup |
| 17 | Comp bio | Simple k-mer models match small neural networks on short-DNA benchmarks once similar sequences are kept in one split | Homology-leakage literature is large | Particular benchmarks | B | 2 | 4 | 3 | 4 | 13 | Needs a domain mentor |
| 18 | Comp bio | Protein localisation scores fall when clustering thresholds tighten | Well established | Little | B | 1 | 4 | 3 | 3 | 11 | Reject |
| 19 | Comp bio | Codon-usage features alone predict expression class across bacteria | Decades of work | Little | B | 1 | 4 | 5 | 2 | 12 | Reject |
| 20 | Sci ML | Physics-informed networks lose to finite differences on 1-D problems at equal CPU time | Published critiques exist | Two-core timing | B | 2 | 5 | 4 | 3 | 14 | Reject |
| 21 | Sci ML | Symbolic regression recovers wrong laws once noise passes a sharp threshold | Noise benchmarks exist | Threshold shape | B | 2 | 5 | 4 | 3 | 14 | Backup |
| 22 | Sci ML | Reservoir models keep attractor statistics after point forecasts have failed | Known in chaos forecasting | Little | B | 1 | 5 | 5 | 2 | 13 | Reject |
| 23 | Medicine | Duplicate rows and other leakage inflate scores on small public clinical tables | Sharma 2026 ([arXiv](https://arxiv.org/abs/2611.18598)); Tareaf et al. 2026 ([arXiv](https://arxiv.org/abs/2609.11838)) | Specific tables only | S\* | 2 | 5 | 5 | 4 | 16 | Best option outside Uzbek; crowded |
| 24 | Medicine | Calibration decays faster than discrimination when a risk model moves between hospitals | Large literature | Little without data access | B | 1 | 4 | 5 | 4 | 14 | Reject |
| 25 | Medicine | Missingness indicators alone predict outcome in public intensive-care data | Known | Little | B | 1 | 4 | 4 | 3 | 12 | Reject |
| 26 | CV | JPEG re-encoding shifts small classifiers more than equal-error noise | Corruption benchmarks | Tiny models | B | 2 | 5 | 3 | 2 | 12 | Reject |
| 27 | CV | Uzbek Cyrillic and Latin look-alike letters set a floor for character-level OCR | OCR confusion work; Ochilov et al. 2026 | Visual floor from fonts | S\* | 3 | 4 | 4 | 3 | 14 | Backup |
| 28 | Agents | Reported agent gains fall within run-to-run variation at typical sample sizes | Evaluation-statistics papers | Reanalysis of public logs | B | 3 | 3 | 5 | 4 | 15 | Data access uncertain |
| 29 | Agents | Tool-call failure rates rise when argument text is in Uzbek Cyrillic | Multilingual agent benchmarks | Uzbek | B | 3 | 3 | 1 | 3 | 10 | Needs paid APIs |
| 30 | Optimisation | At a fixed two-core time budget, random search matches Bayesian tuning for small text classifiers | Tuning benchmarks | Wall-time framing | B | 2 | 5 | 5 | 2 | 14 | Reject |

## Reading the table

- Rows 1 to 6 and 8 were checked by search (S). Rows 7, 9, 10, 23 and 27 were checked lightly (S\*). The other 18 rows are B, and their gap scores are unverified.
- Two rows score above row 2 but are not separate studies: row 9 is a baseline for row 1, and row 10 is a control for row 2.
- Uzbek rows lead because the researcher can check outputs by eye and needs no GPU. Most rows in other areas have thin gaps or need a specialist.
- The table scores judgement, not data. A one-point difference means nothing.
