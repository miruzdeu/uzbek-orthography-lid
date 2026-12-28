# Novelty check: C1, "The orthography tax"

Date: 2026-12-28. Marks: "(not read in full)" means only the abstract, record or README was read. Bib keys refer to `../references/references.bib`.

## Verdict

**C1 as proposed does not survive.** Part (a) is already done, several times, since August 2026. Part (c) is partly done. Part (b), language identification, was not found in any source, and a small pilot shows a large effect. The project should be rebuilt around (b).

| Part | Status | Closest work |
|---|---|---|
| (a) token ratios by spelling, production tokenizers | **Already done** | `yoldoshxojayev2026`, `qodiraliyev2026`, `rozimatov2026`, `ibadullaev2026`, `abdullayev2026` |
| (b) language-ID failure by orthography | **Not found for Uzbek or for the reform; partly done in general** | `tichy2026chalis`, `hakimov2026turkicnlp`, `kargaran2023glotlid` |
| (c) classifier loss when train and test spelling differ, plus fixes | **Partly done** | `rajabov2026`, `yoldoshxojayev2026`, `norbaev2026uzblimp` |

## Two factual errors in the C1 premise

1. **The reform is no longer unfinished.** The Senate approved the law on 10 September 2026 ([Legal Alliance](https://legalalliance.uz/en/news/novyy-uzbekskiy-alfavit-28-bukv-senat)). The revised alphabet was announced on 21 October 2026 and takes effect on 22 April 2027 ([gov.uz news item](https://gov.uz/en/uzbmb/news/view/241113)). Two of the repositories below also give 21 October as the adoption date, and one gives the law number as ÖRQ-1184. The law text itself was not opened.
2. **The letters are ö ğ ş ç, not õ/ŏ.** The õ and ō forms belong to earlier proposals. The transliteration tool of Salaev et al. (`salaev2022`) predates the law, so do not use its "New Latin" output as the 2026 alphabet. Keep õ only as a clearly labelled historical variant, or drop it.

## (a) Token counts: already done

- **`yoldoshxojayev2026`** (public repository with a compiled preprint; no arXiv listing was found). This is the direct scoop. It has nearly the same conditions as C1: U+02BB, ASCII, backtick, U+2019, random mixture, the 2026 alphabet, half-reforms and Cyrillic. It uses FLORES-200 and Belebele with seven tokenizers. Relative to ASCII typing, the new alphabet changes token counts by -3.0% to +1.3%. Relative to U+02BB, Cyrillic costs +10% to +56%. It also measures LLM accuracy, API cost and training.
- **`qodiraliyev2026`**: trained and production tokenizers, four apostrophe forms and the new alphabet. The apparent saving of about 14% comes from SentencePiece splitting at script boundaries, and falls below 1% when that is switched off.
- **`ibadullaev2026`** (not read in full): code deposit for an article submitted to PeerJ Computer Science on the same question.
- **`rozimatov2026`** (not read in full): six tokenizers, Latin, Cyrillic and the reform.
- **`abdullayev2026`** (README and result table read): nine tokenizers, three alphabets.
- **`hakimov2026turkicnlp`**: token cost of Turkic text before and after conversion to the Common Turkic Alphabet.
- Background: `petrov2023`, `ahia2023` and `wegmann2025` established the general effect. "Tokenization tax" is already a named measure in `levchenko2026`, so **"orthography tax" is not a fresh coinage either**.

What is left is only a larger tokenizer list. That is replication, not a contribution.

## (b) Language identification: open

Five differently worded searches, plus text searches of the closest repositories, found no measurement of how language identifiers treat Uzbek by apostrophe code point or in the 2026 alphabet.

- **`tichy2026chalis`** is the closest in idea. It tests four identifiers on transliterated text, removed diacritics and look-alike characters. Three of the four score zero on Cyrillic text transliterated to Latin. Uzbek and real spelling reforms are absent.
- **`hakimov2026turkicnlp`** (v6, Table 20) reports GlotLID on Uzbek at 100% on 20 challenge sentences and 97.3% on natural sentences. It uses one orthography and does not vary the spelling. It uses the word "reform" nowhere in its LID test.
- **`benton2025`** shows that realistic synthetic spelling variation in the training data repairs LID for romanized Indic text. **The repair method is therefore known**; applying it to a legal reform is not.
- **`kargaran2023glotlid`** and **`fedorova2026openlid`** cover confusion between close relatives and note that even a small false-positive rate ruins a low-resource corpus.

### Pilot run for this check

Data: 1,012 FLORES-200 devtest sentences in each spelling, converted by the author of `yoldoshxojayev2026` (commit 2b58ba8, CC BY-SA 4.0). Turkish control: 1,000 sentences of UD Turkish PUD. All detectors come from PyPI and run on CPU. Values are the percentage labelled Uzbek.

| Detector | U+02BB | ASCII ' | backtick | U+2019 | 2026 alphabet | Cyrillic |
|---|---:|---:|---:|---:|---:|---:|
| fastText lid.176.ftz, whole sentence | 92.9 | 68.4 | 61.5 | 65.8 | **16.6** (80.5 Turkish) | 0.0 |
| same, `fast-langdetect` default (first 80 characters) | 80.2 | 48.4 | 41.3 | 44.0 | **16.2** | 0.2 |
| CLD3 | 99.9 | 99.9 | 99.9 | 99.9 | **77.8** (19.3 Azerbaijani) | 0.0 |
| CLD2 | 99.9 | 99.9 | 99.9 | 99.9 | **97.8** | 99.9 |
| heliport (HeLI) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 99.9 |

`lingua` and `eld` have no Uzbek label, so they cannot be tested for this. For n = 1,012 the 95% Wilson interval is at most about ±3 points.

Reversing the new letters (ö→oʻ, ğ→gʻ, ş→sh, ç→ch) before detection:

| | lid.176.ftz | CLD3 | CLD2 |
|---|---:|---:|---:|
| Uzbek, 2026 alphabet, reversed: labelled Uzbek | 92.9 | 99.9 | 99.9 |
| Uzbek, 2026 alphabet, marks stripped: labelled Uzbek | 53.2 | 99.5 | 99.1 |
| Real Turkish, untouched: labelled Uzbek | 0.0 | 0.2 | 0.0 |
| Real Turkish, reversed: labelled Uzbek | **7.1** | 0.4 | 0.1 |

What the pilot does and does not show:

- The failure is large but **depends on the detector**. CLD2 barely notices the reform. "LID fails on reformed Uzbek" without naming the detector would be false.
- Recovery to 92.9% is **true by construction**, because the text was converted from old spelling in the first place. It is not evidence that the repair works on native text.
- The obvious repair has a cost. On lid.176.ftz it turns 7.1% of real Turkish into Uzbek. Turkish web text far outnumbers Uzbek, so this could swamp an Uzbek corpus. That trade-off is the real research question.
- lid.176.ftz is the compressed model. GlotLID, OpenLID and the NLLB identifier were not tested, because Hugging Face is unreachable.

## (c) Classifier mismatch: partly done

- **`rajabov2026`** (abstract record only, not read in full): four encoders on SIB-200, five seeds. Training on Latin and testing on Cyrillic loses 0.215 to 0.742 macro-F1. Training on Cyrillic or on both scripts did not close the gap for most models. This covers the core design and one of the proposed fixes.
- **`yoldoshxojayev2026`**: the 2026 alphabet lowers LLM reading accuracy by 3.1 to 9.6 points in seven model runs, apostrophe variants have no significant effect, back-conversion removes the gap, and fine-tuning on new text closes it for one model.
- **`norbaev2026uzblimp`**: training in one alphabet and testing in another costs 5.0 to 47.8 points on grammar judgements.
- **Not found:** the same test for sentiment, for real noisy user text, for cheap character or word n-gram classifiers, or for apostrophe variants in supervised classifiers.
- A warning about the data: the Kuriyozov review files hold **no Cyrillic lines**, and U+02BB follows o/g only 8 times against 3,003 ASCII apostrophes in the two manually annotated files. So Cyrillic and 2026 versions must be synthetic, and "normalisation fixes it" is close to a tautology on synthetic text. The same files contain exact duplicates (62 of 1,634 negative; 818 of 3,042 positive), which must be removed before splitting.

## What may still be claimed

1. The first measurement *we could find* of language-identification accuracy for Uzbek across apostrophe code points, Cyrillic and the 2026 alphabet, for named detectors and versions.
2. A description of where the errors go (Turkish, Azerbaijani, Tajik, Russian) and which detector designs resist the change.
3. A measured trade-off between recovering Uzbek and falsely capturing Turkish and other relatives, for several repairs.
4. A supporting result: how far spelling affects cheap sentiment classifiers on real reviews.
5. An independent replication of the token results, labelled as replication and citing the work above.

## What must NOT be claimed

- That this is the first study of the reform and tokenization, of apostrophe variants and tokenizers, or of the reform and LLM accuracy.
- That Uzbek's reform is unfinished, or that its letters are õ or ŏ.
- That the new alphabet makes Uzbek cheaper or dearer in general. Published signs differ by tokenizer.
- That LID "fails" on reformed Uzbek without naming detectors, or that GlotLID or FineWeb-2 is affected. Neither was tested.
- That synthetic spelling variation as a training fix is new (`benton2025`).
- That normalisation "solves" the problem on text that was itself machine-converted.
- That converted text is native 2026 writing.
- "First ever". Use "to our knowledge", with the search date.

## Search limits

Searches covered the open web, arXiv, Zenodo/DataCite, GitHub and PyPI in English. Uzbek- and Russian-language journals and Telegram were not searched systematically. The reform was signed two months ago, and at least seven related items appeared between August and December 2026, so **repeat this check immediately before submission**.
