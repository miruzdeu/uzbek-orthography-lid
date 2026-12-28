# Independent reproducibility check: language ID on 2026-alphabet Uzbek (E2/E4)

Checked 2026-12-28. I wrote my own code from the spec first and recorded my numbers (runs `run_wbvj0qz7hemzq198wraxytcz01` and `run_nnmhm7ntwnjcren8mzwwfzmzv9`, env `uzbek-nlp.0d15a4519f9a`). Only after that did I read `source-code/` and `results/`.

## Setup (mine)

- Uzbek: FLORES devtest `latin_ascii`, `latin_okina`, `new2026`, 1012 lines each.
- Turkish: `# text = ` lines of the top-level `.conllu` files of UD_Turkish-PUD/Kenet/BOUN, at least 5 whitespace words, exact duplicates removed per treebank. That gives PUD 975, Kenet 15112, BOUN 7644, **23731** in total, with no sentence shared between treebanks. Searching subfolders would also pick up BOUN's `not-to-release/` file and give 23739, so leaving it out is correct.
- fastText: `lid.176.ftz` from the fast-langdetect package (938,013 bytes), `predict(k=1)`, top label `uz`.
- CLD2: `pycld2.detect`, top language `uz`. An error counts as not Uzbek; there were 10 errors across all sets.
- CLD3: `cld3-asm` 4.0.0 through node.
- Retry: if the text is not labelled Uzbek, map ö→o+mark, ğ→g+mark, ş→sh, ç→ch (capitals too), then ask again.

## Claims vs my numbers

| claim | claimed | mine | match? |
|:--|--:|--:|:--|
| fastText recall, ASCII | 68.4% | 692/1012 = 68.38% | yes |
| fastText recall, U+02BB | 92.9% | 940/1012 = 92.89% | yes |
| fastText recall, 2026 | 16.6% | 168/1012 = 16.60% | yes |
| CLD3 ASCII / U+02BB / 2026 | 99.9 / 99.9 / 77.8 | 99.90 / 99.90 / 77.77 with `create(0,1000)`; **49.31 / 49.31 / 39.72 with `create()` defaults** | yes, but only with a raised byte limit (see below) |
| CLD2 ASCII / U+02BB / 2026 | 99.9 / 99.9 / 97.8 | 99.90 / 99.90 / 97.83 | yes |
| fastText retry U+02BB: recall | 92.9% | 92.89% | yes |
| fastText retry U+02BB: Turkish labelled uz | 2475 / 23731 | **2409** / 23731 with the 4-letter map; 2475 with the authors' `back()` | partly: the gap comes from how the repair is defined |
| fastText retry ASCII: recall | 69.0% | **70.26%** (711) with the 4-letter map; 68.97% (698) with `back()` | partly: same cause |
| fastText retry ASCII: Turkish labelled uz | 5 / 23731 | 5 / 23731 | yes |
| CLD2 second opinion: recall | 97.9% | 991/1012 = 97.92% | yes |
| CLD2 second opinion: Turkish labelled uz | 1 / 23731 | 1 / 23731 | yes |

Other results (not claimed): CLD2 retry gives 99.9% recall with 29 Turkish labelled uz. CLD3 retry (0,1000) gives 99.9% with 238. With bestEffort on, CLD2 gives 99.7% on 2026 text. The only Turkish sentence CLD2 calls Uzbek is "Haydi oradan be maskara ."

## Code review (`orthography.py`, `exp2_common.py`, `exp4_repair.py`)

1. **The retry is not the 4-letter map the paper describes.** `back(t, v) = to_variant(new_to_canon(t), v)` first runs `canon()`. That rewrites *every* apostrophe after a letter, including the ones Turkish uses before suffixes on proper nouns (`EMicro'ya` → `EMicroʻya`, `Doss'un` → `Dossʼun`). It changed 2927 Turkish sentences beyond the 4 letters and flipped 72 labels, which accounts for all 66 extra false positives (2475 vs 2409). In the ASCII variant it also turns the Uzbek tutuq ʼ (U+02BC, 230 occurrences in `new2026`) into `'`, which moves recall from 70.3% to 69.0%. Neither choice is a bug, but the paper must describe the repair as "convert back + normalise all apostrophes" or switch to the 4-letter map. The conclusion holds either way: the U+02BB retry costs about 10% of Turkish.
2. **CLD3 depends on its byte limit.** The code uses `create(0, 2000)`. With cld3-asm's defaults, recall on *current* Uzbek is 49.3%, not 99.9%. The paper must state the setting and note that default deployments behave very differently.
3. **CLD2 errors are silently counted as non-Uzbek** (10 cases). This is harmless here but should be reported.
4. **`new2026.txt` does not come from `orthography.to_variant`.** It matches only 748/1012 lines exactly (924 if apostrophe type is ignored), and 4 U+02BB marks are left in it. The script prints this ratio but does not act on it. The test set comes from the yold converter, and the paper should say so.
5. **No leakage found** for the small model. X-WMT Uzbek (900) has no exact or 8-word-run overlap with FLORES, and X-WMT tr/az has no overlap with UD Turkish. Training and test sets are separate.
6. Minor: the reported Wilson intervals are fine. `exp2_common.ft` is a direct model call, as claimed. Note: `source-code/__pycache__/orthography.cpython-313.pyc` has the timestamp 13:32:50 today. My import cell ran with `sys.dont_write_bytecode=True`, so it is probably not mine, but I cannot rule that out.

## Hostile-review weaknesses and what the paper must do

1. **Synthetic 2026 text with no native text.** All 2026 numbers come from automatic conversion of FLORES, and the converter leaves 105 words unconverted (build.log). Real 2026 writing will mix ö with oʻ, contain typos, and include Turkish/Russian loans. *Must:* call it simulated text in the title and abstract, and add even ~200 hand-written or published 2026-alphabet sentences, or a mixed-orthography condition.
2. **The fastText result is for the compressed `lid.176.ftz`, not `lid.176.bin`, NLLB's LID or GlotLID,** which are what large crawls (CCNet, FineWeb-2, MADLAD) actually use. *Must:* rerun with `lid.176.bin` and at least one modern LID (GlotLID or OpenLID), or limit the claim to "the ftz model".
3. **Length is confounded.** The Uzbek FLORES sentences have a median of 17 words, the Turkish ones 10–14, and web lines are often shorter. On the first 5 words of each 2026 sentence, CLD2 recall falls from 97.8% to 82.5% and fastText-retry to 53.5%. *Must:* report recall and false positives for matched lengths (e.g. 5/8/12 words) on both sides.
4. **The precision scenario is arbitrary.** The ratios of 1:1, 10:1 and 100:1 Turkish to Uzbek are assumed, not measured, and UD treebanks are clean edited text, not web text. *Must:* justify the ratio from crawl statistics (e.g. CommonCrawl language shares), use web-domain Turkish/Azerbaijani, and show precision across a range rather than at chosen points.
5. **FLORES and its domain may be in the training data, and the setup is narrow.** FLORES is widely used and could be in modern LID training sets, and Wikipedia-style news is the easiest domain. The detector settings (CLD3 byte limit, top-1 only, no threshold) shape the headline numbers. *Must:* state the possible contamination, add an out-of-domain Uzbek set (e.g. the UzTransliterator test docs or the reviews), and show threshold sensitivity (precision-recall over fastText probability).
