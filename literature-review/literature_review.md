# Literature review: three candidate projects on Uzbek spelling

Language identification under Uzbekistan's 2026 alphabet is the strongest of the three candidates. It has the widest gap and an effect already visible in a pilot, and its answer matters to people who build web corpora. The original "orthography tax" proposal does not win, because its token-counting core was published by others between August and December 2026. "(not read in full)" marks a source known here only from its abstract, record or README.

## Candidate 1: Language identification after the reform

Language identification decides which web pages enter a language's training corpus, so its errors are inherited by everything trained later. FineWeb2 builds corpora for more than 1,000 languages from Common Crawl, adapting one automatic pipeline to each ([Penedo et al. 2025](https://arxiv.org/abs/2506.20920)) (not read in full). For small languages precision matters most: [Kargaran et al. 2023](https://doi.org/10.18653/v1/2023.findings-emnlp.410) point out that a false-positive rate as low as 0.01 can leave a low-resource corpus about half noise.

Related languages are the usual source of error. GlotLID's authors list closely related languages and unclean data among the main obstacles. OpenLID-v3 was built around the same problem and reports that Serbian in Latin script had been taken for Bosnian or Croatian by its predecessor ([Fedorova et al. 2026](https://doi.org/10.18653/v1/2026.vardial-1.23)). That case is a useful parallel, since there too the script, and not the language, caused the error. For the Turkic family, a toolkit evaluation found that GlotLID identified natural Uzbek sentences at 97.3%, while Gagauz was labelled Turkish in 18 of 20 sentences ([Hakimov 2026](https://arxiv.org/abs/2602.19174)). Uzbek looks solved there, but only one spelling was tested.

Changing the surface form breaks identifiers that look reliable. On CHALIS, three of four systems scored zero on Cyrillic text transliterated into Latin letters, whereas removed diacritics did much less harm ([Tichý and Libovický 2026](https://arxiv.org/abs/2606.06088)). The benchmark contains neither Uzbek nor an official spelling reform. The Uzbek change is unusual because it adds letters that Turkish already uses, so the text moves *towards* a much larger relative.

Repairs exist, but their side effects here are unknown. Training on varied synthetic romanisations raised F1 for 20 Indic languages from a previous best of 74.7% to 85.4% ([Benton et al. 2025](https://doi.org/10.18653/v1/2025.emnlp-main.117)). Identifiers based on unigram tokenisation reach 69% accuracy with five labelled samples per language ([Meister et al. 2026](https://arxiv.org/abs/2602.17655)) (not read in full), which suits a two-core machine. Neither study asks whether adapting one language to new letters damages recognition of its neighbour.

A pilot shows that the question is live. fastText's compressed lid.176 model labelled 92.9% of 1,012 Uzbek sentences correctly in the official 1995 spelling, 68.4% with ASCII apostrophes and 16.6% in the 2026 alphabet. CLD2 still managed 97.8% on the new alphabet. Reversing the new letters restored lid.176, yet it also turned 7.1% of 1,000 Turkish sentences into "Uzbek". Details are in `novelty_check.md`.

Open questions are therefore which detector designs resist the change, how length affects it, and which repair protects Turkish. The main weakness is coverage: GlotLID and OpenLID, the systems that matter most for current corpora, cannot be downloaded in this environment. All 2026-alphabet text is also machine-converted, so native text remains untested.

## Candidate 2: Sentiment classification across spellings

Uzbek sentiment analysis has usable public data but has treated spelling as a cleaning step. The first annotated corpus combined app reviews labelled by hand with a larger machine-translated set, and its best model reached 88.89% accuracy on the manual data ([Kuriyozov et al. 2022](https://doi.org/10.1007/978-3-031-05328-3_15)) (not read in full). Restaurant reviews followed, with 91% for the best model and gains from preprocessing such as stemming ([Matlatipov et al. 2022](https://arxiv.org/abs/2205.15930)) (not read in full). A 15-category news dataset extended supervised work to topics, where a BERT-type model did best ([Kuriyozov et al. 2023](https://arxiv.org/abs/2302.14494)) (not read in full).

Pretrained Uzbek models are tied to the script they were trained on. UzBERT gave Uzbek its first published monolingual BERT ([Mansurov and Mansurov 2021](https://arxiv.org/abs/2108.09814)) (not read in full). For topic classification on SIB-200 ([Adelani et al. 2024](https://arxiv.org/abs/2309.07445)) (not read in full), four encoders trained on Latin lost 0.215 to 0.742 macro-F1 on Cyrillic, and training on both scripts did not close the gap for most of them ([Rajabov 2026](https://doi.org/10.5281/zenodo.25589262)) (not read in full). That study had only 204 test sentences and some collapsed runs, so the failure of mixed training needs repeating.

Grammar tests point the same way. Models trained in one Uzbek alphabet and tested in the other lost 5.0 to 47.8 points, and the 2026 spelling cost larger open models 6.8 to 18.0 points ([Norbaev and Matniyozov 2026](https://arxiv.org/abs/2612.01807)). Prompted chat models barely changed, which suggests that scale or instruction tuning hides part of the problem.

Whether normalisation helps is less open than it seems. In LLM reading tests, apostrophe variants made no significant difference, the 2026 alphabet cost 3.1 to 9.6 points, and converting back removed the loss ([Yoldoshxojayev 2026](https://github.com/BilolbekYoldoshxojayev/uzbek-alphabet-llm)). Its author notes that this tests his own conversion and not native writing. In retrieval, training on an even mixture of native and Latinised queries nearly closed the script gap ([Chari et al. 2025](https://arxiv.org/abs/2505.08411)) (not read in full), which disagrees with Rajabov's result for classification. Model size, data size or task may explain the difference, and no Uzbek study separates them.

The remaining gap is narrow: sentiment, real noisy reviews, apostrophe variants and cheap n-gram models. The data limit it further. The Kuriyozov files contain no Cyrillic reviews and almost no official U+02BB marks, so most conditions must be generated. They also hold exact duplicates, including 818 of 3,042 positive reviews, which would inflate scores if they crossed the train and test split. An exact inverse conversion would make a normalised score equal the original by design. A worthwhile version would therefore stress *unknown or mixed* spelling and measure conversion errors, not celebrate recovery.

## Candidate 3: Reliability of alphabet converters

Nearly every result on the new alphabet rests on converted text, yet converters are mostly checked by their own authors. Early work learned Cyrillic-Latin conversion from dictionary words, with character-level F1 of 0.9992 towards Latin and 0.9959 towards Cyrillic ([Mansurov and Mansurov 2021](https://arxiv.org/abs/2101.05162)) (not read in full). A later rule-based tool with an exception list covered three alphabets and scored word-level F1 between 0.89 and 0.94 on about 9,600 dictionary words ([Salaev et al. 2022](https://arxiv.org/abs/2205.09578)). Those two sets of figures use different units and cannot be ranked. The second tool's "New Latin" also predates the law and follows an earlier proposal.

Conversion into the 2026 alphabet is harder than conversion out of it. The sequence "sh" may be one sound or a separate s and h, and foreign words containing "sh" or "ch" should often stay unchanged. Yoldoshxojayev's lexicon-based converter missed 13 of 709 sampled candidate words, and 7 of 100 sampled sentences held an error; the checker was its author. A separate three-way tool reports 99.89% exact round trips over 72,629 words ([Abdullayev 2026](https://github.com/nuriddinabdullayev611-boop/UzScriptBench)) (not read in full). A round trip can succeed while the middle form is wrong, so it measures reversibility and not correctness.

Family-wide tools have the same limit. TurkicNLP reports fully reversible conversion for all but one of its languages, and names round-trip consistency as its substitute for missing gold parallel text ([Hakimov 2026](https://arxiv.org/abs/2602.19174)). In a comparison of two Turkic script-unification schemes, neither won on entity recognition ([Zhang 2026](https://arxiv.org/abs/2608.09356)). That work first collapsed ten apostrophe-like characters into one, a step that shapes Uzbek input but was not itself evaluated.

Converter errors matter because they can pass for model behaviour. A model penalised for reading a wrongly converted name is being tested on noise. The grammar benchmark by Norbaev and Matniyozov applied manual fixes after automatic conversion, which implies that automatic output alone was not good enough for them.

One targeted search found no independent comparison of converters, although at least five open tools examined here convert to the new alphabet. The missing study is small: draw words where tools disagree, have native speakers label them without seeing the tool names, and report error by category. The researcher's reading of both scripts is a real advantage here. The weaknesses are a modest scientific question, tools that change monthly, and the need for a second annotator. The official spelling rules must also be read first, because the law's summary leaves some usage to them ([Legal Alliance 2026](https://legalalliance.uz/en/news/novyy-uzbekskiy-alfavit-28-bukv-senat)).

## Comparison and selection

| Criterion | 1. Identification | 2. Sentiment | 3. Converters |
|---|---|---|---|
| Closest prior work | Same idea, other languages | Same design, other task | Self-evaluations only |
| Width of gap | Wide | Narrow | Medium |
| Pilot evidence | Large, detector-dependent effect | Data problems found | None |
| Could a negative result still matter? | Yes, if repairs are safe | Hardly | Yes, if tools agree |
| Main threat | GlotLID and OpenLID unreachable | Circular normalisation | Needs human labels |
| Audience | Corpus builders, multilingual NLP | Uzbek NLP | Uzbek NLP, software |

**Selected: Candidate 1, with a small Candidate 3 inside it.** The working question is: *when a language adopts letters used by a larger relative, which language identifiers lose it, and which repairs recover it without capturing the relative?* Uzbek is the case, and the question reaches beyond Uzbek.

The converter check supplies the error bar that Candidate 1 needs, since all its test text is converted. Candidate 2 can appear as one short downstream table or be dropped. Token counts belong in a background table labelled as replication.

The choice would change in two cases. If a new search finds a paper on identification under the reform, Candidate 3 becomes the best remaining option. If GlotLID and OpenLID cannot be obtained, Candidate 1 stays valid but must be limited in its title and abstract to the detectors tested.

Coverage: except for the Yoldoshxojayev preprint and the TurkicNLP and pilot data, which were read directly, the papers reached this review as an automatic summary of their full text, so check an exact number against the paper before reuse. Two Zenodo pages could not be fetched and were read through their DataCite records instead. Work in Uzbek- or Russian-language journals may be missing.
