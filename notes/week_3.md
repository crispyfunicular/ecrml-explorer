# Week 3 notes

> **In short**
>
> **Task:** give each verdict or paragraph its [domain](../GLOSSARY.md#domain) of the Charter (Articles 8 to 14), with a local LLM (`qwen2.5:3b`) instead of the Week 2 zero-shot pipeline.
>
> | | Pipeline (Week 2) | LLM (Week 3) |
> |---|:---:|:---:|
> | Verdicts right (140) | 78% | **79%** |
> | Paragraphs right (30) | **60%** | 43% |
> | Speed | 1 text/s (CPU) | **2.4 texts/s** (GPU) |
>
> - **Agreement: 78%**, but they share half of their mistakes, so agreeing is not being right.
> - **Where the text goes in the prompt matters** for small models: right after the context, not at the end.
> - **Temperature 0**: the same answer at each run.
> - **Few-shot examples (v2)** fix 7 texts but break 6: no real gain, and the examples leak from the test set.
> - **A JSON schema** makes every answer valid, even at a high temperature.
>
> Details: [Step 1](#step-1-temperature-and-seed) · [Step 2](#step-2-the-week-2-task-with-the-llm) · [Step 3](#step-3-the-llm-against-the-week-2-pipeline) · [Step 4](#step-4-few-shot-prompt-v2) · [Extensions](#extensions)

## The task
**Find the [domain](../GLOSSARY.md#domain) of the [ECRML Charter](https://www.coe.int/en/web/european-charter-regional-or-minority-languages) that a text of the corpus is about.**

[Part III](../GLOSSARY.md#part-ii-and-part-iii) of the Charter lists concrete measures for the regional or minority languages, in seven fields of public life. Each field has its own article:

| Article | Domain (official title of the article) |
|---|---|
| 8 | Education |
| 9 | Judicial authorities |
| 10 | Administrative authorities and public services |
| 11 | Media |
| 12 | Cultural activities and facilities |
| 13 | Economic and social life |
| 14 | Transfrontier exchanges |

The texts to classify are [verdicts](../GLOSSARY.md#verdict) and [paragraphs](../GLOSSARY.md#paragraph) of the [evaluation reports](../GLOSSARY.md#evaluation-report). For each text, the system must answer with the number of the article whose domain the text is about. Examples:

| Text (example) | Expected domain |
|---|---|
| Verdict: "make available pre-school education in Meänkieli [...]: the Committee of Experts considers this undertaking partly fulfilled" | 8 (education) |
| Verdict: "allow documents and evidence to be produced in Basque in proceedings concerning administrative matters [...]" | 9 (judicial authorities) |
| Paragraph: "Several universities that offer tuition in Finnish also teach in Meänkieli [...]" | 8 (education) |

This domain is useful for the app: it lets the user filter the verdicts and the paragraphs by domain (for example, only education), and it gives a domain to the paragraphs of the recent reports, which have no article heading.

- **Week 2** did this task with a zero-shot classifier (`valhalla/distilbart-mnli-12-9`, in `enrich_corpus.py`): 78% of the verdicts and 60% of the paragraphs right, on a sample of 140 verdicts and 30 hand-annotated paragraphs on Spain and Sweden (`results/domain_sample.csv`).
- **Week 3** does the same task with the local LLM (`qwen2.5:3b`, in `llm_enrich.py`), on the same sample, and compares the two systems (Steps 2 to 4). LLMs are more and more used to annotate texts in the social sciences (Gilardi et al., 2023; Ziems et al., 2024), but their answers have to be checked against a reference. This week, the LLM can also answer `none` for a text about no domain.

## Step 1: temperature and seed
`generation_check.py` sends the same prompt 9 times to `qwen2.5:1.5b` (at most 60 tokens per answer): explain in two sentences the [undertaking](../GLOSSARY.md#undertaking) [8.1.aiii](https://rm.coe.int/1680695175#page=4) of Sweden on pre-school education in Meänkieli.

In the [text of the Charter](https://rm.coe.int/1680695175#page=4), Article 8, paragraph 1, sub-paragraph a (pre-school education) offers four options, and Sweden chose option iii for Meänkieli:

> 1 With regard to education, the Parties undertake, within the territory in which such languages are used, according to the situation of each of these languages, and without prejudice to the teaching of the official language(s) of the State:  
> a i to make available pre-school education in the relevant regional or minority languages; or  
> ii to make available a substantial part of pre-school education in the relevant regional or minority languages; or  
> **iii to apply one of the measures provided for under i and ii above at least to those pupils whose families so request and whose number is considered sufficient;** or  
> iv if the public authorities have no direct competence in the field of pre-school education, to favour and/or encourage the application of the measures referred to under i to iii above;

The prompt sent to the model, with the wording of the undertaking as it appears in the verdict table of the 8th report on Sweden (`SWE_8th_ER_MIN-LANG(2022)16E_s3_v69`):

> Explain in two sentences what this undertaking of the European Charter for Regional or Minority Languages asks Sweden to do: "make available pre-school education in Meänkieli or a substantial part of pre-school education in Meänkieli at least to those pupils whose families so request and whose number is considered sufficient".

| Setting | The 3 answers | Content | Example |
|---|---|---|---|
| (1) Temperature 0 | Identical (once, a slightly different second sentence in the first run) | Correct | "[...] This must be done if there are enough such requests to justify providing this service." |
| (2) Temperature 1.0 | Three different answers | Factual mistakes | Meänkieli called "a Finnish dialect", "an indigenous language", "the region's majority language, primarily Finnish" |
| (3) Temperature 1.0, seed 42 | Identical | Misreads the condition on the number of pupils | "even if not all requests can be met due to insufficient numbers" |

### What differs between the 3 blocks and why?
(1) With temperature 0, the model always takes the most probable token, so the answer is always the same (almost: the very first run of my first test had a slightly different second sentence). (2) With temperature 1.0, the model samples among the probable tokens with a new random seed each time, so the answers change, and less probable tokens bring factual mistakes. (3) With a fixed seed, the random draws are the same at each run, so the answer is repeated, but it is still a random answer, here with a misreading of the undertaking. In all blocks, the 60-token limit cuts the longer answers in the middle of a sentence.

### Which setting will I use for my project's task and why?
I will use **temperature 0**, because my task is a **classification**: the same text must always get the same [domain](../GLOSSARY.md#domain), and I do not want creativity but the most probable answer. A fixed seed with temperature 1.0 also repeats the same answer, but it is only one random draw: another seed would give another answer, and the higher temperature brings more mistakes. Temperature 0 also makes the **comparison with the Week 2 pipeline** fair, since the pipeline always gives the same answer.

## Step 2: the Week 2 task with the LLM
- `prompts.py` contains `PROMPT_V1`, in four parts:
  1. **Role and context**: the model is an expert in language rights who reads the evaluation reports of the Charter. The text to classify comes right after this part (see below why).
  2. **Task**: choose the domain of the text among a list of possible answers: the seven [domains](../GLOSSARY.md#domain), with the official titles of Articles 8 to 14, plus `none`.
  3. **Constraints**: choose the main subject of the text, not a word that only appears in it, and choose `none` if the text is about no specific domain.
  4. **Output format**: answer only with a JSON object `{"domain": "<key>"}`.
- `llm_enrich.py` contains `llm_classify(text, retries=2)`, with `qwen2.5:3b`, temperature 0 and `format="json"`. The answer must be a JSON object `{"domain": "<key>"}` whose key is one of `8` to `14` or `none`; otherwise the function asks again. The function never crashes: if Ollama does not answer, or if there is still no valid answer after the retries, it returns `{"domain": "unknown", ...}`.
- `none` and `unknown` are different: `none` is an answer of the model (the text is about no domain), `unknown` means that the function got no valid answer.
- With temperature 0, asking the same question again gives the same wrong answer, so a retry shows the model its invalid answer and repeats the expected format.

### Where to put the text in the prompt
In my first version, the text was at the end of the prompt, after the instructions. I tested the two positions with the three models available on my computer, first on the verdict on pre-school education in Meänkieli (the whole verdict, and the undertaking alone; expected answer: 8), then, with the text after the context, on 7 test texts (the four texts of the table below, the undertaking on pre-school education alone, a judicial undertaking and a media undertaking):

| Model | Size | Position of the text in the prompt | Texts | Answer |
|---|---|---|---|---|
| `qwen2.5:3b` | 3 billion parameters (1.9 GB) | at the end | pre-school education | 14 (transfrontier exchanges), 10, or `"14: transfrontier exchanges"` (not a valid key) |
| `qwen2.5:3b` | 3 billion parameters (1.9 GB) | after the context | pre-school education | **8** |
| `qwen2.5:3b` | 3 billion parameters (1.9 GB) | after the context | 7 test texts | **5 of 7 right**; 10 for the procedural paragraph and for the judicial undertaking |
| `qwen2.5:1.5b` | 1.5 billion parameters (1.0 GB) | at the end | pre-school education | 9 or 10 |
| `qwen2.5:1.5b` | 1.5 billion parameters (1.0 GB) | after the context | pre-school education | 10 (8 for the undertaking alone) |
| `qwen2.5:1.5b` | 1.5 billion parameters (1.0 GB) | after the context | 7 test texts | 3 of 7 right; 10 for the 4 others, including "Yes." and a cake recipe |
| `mistral-nemo` | 12 billion parameters (7.1 GB) | at the end | pre-school education | **8** |
| `mistral-nemo` | 12 billion parameters (7.1 GB) | after the context | pre-school education | **8** |
| `mistral-nemo` | 12 billion parameters (7.1 GB) | after the context | 7 test texts | **5 of 7 right**; `none` for the procedural paragraph (expected: 13), 10 for the judicial undertaking |

The position of the text changes the answer of the 3b model, but the 1.5b model answers 10 by default in both positions. The larger `mistral-nemo` gives the right answer in both positions, so the position of the text matters most for the small models. On the 7 test texts, it has the same score as the 3b model (5 of 7), with the same mistake on the judicial undertaking; its answer `none` for the procedural paragraph is even defensible, since only the heading in the report gives its domain. It is four times bigger, so I keep `qwen2.5:3b`. This sensitivity to the format and the order of the elements of a prompt is a known weakness of language models (Sclar et al., 2024).

### Tests on four documents

| Document | Expected | Answer | Attempts |
|---|---|---|---|
| Verdict, pre-school education in Meänkieli (`SWE_8th_ER_MIN-LANG(2022)16E_s3_v69`) | 8 | 8 | 1 |
| Paragraph "The Committee of Experts is not in a position to conclude [...]" (`ES-4th-ER-CM-2015-147E_s4_p640`) | 13 (from the heading in the report) | 10 | 1 |
| Very short text: "Yes." | none | none | 1 |
| Off-topic text: a cake recipe | none | none | 1 |

The paragraph gets the same wrong answer as the Week 2 pipeline: only its heading in the report gives its domain.

### Can I make it fail?
- With `qwen2.5:3b`, I could not get an invalid answer: not without `format="json"`, not with temperature 1.5 or 2.0, and not with a text that asks for another format ("Answer with the full name of the domain in French, not with its number"). The high temperature only changes the domain: "Yes." became 14 and the verdict on pre-school education became 12.
- With `qwen2.5:1.5b`, without `format="json"` and with temperature 1.5, the very short text "Yes." gave `unknown` after 3 attempts: the model answered three times with the name of the domain instead of its key (`{"domain": "administrative authorities and public services"}`), even after the retry message.

## Step 3: the LLM against the Week 2 pipeline
`python llm_enrich.py --compare` classifies the 170 texts of the Week 2 sample (`results/domain_sample.csv`) with `PROMPT_V1` and saves `results/llm_vs_pipeline.csv` (doc_id, type, gold_domain, pipeline_prediction, llm_prediction, agree, attempts, text). It took 1 minute 16 seconds; no answer needed a retry.

**Agreement rate: 132/170 (78%).** An agreement between two annotators, or two systems, shows that they are consistent, not that they are right (Artstein & Poesio, 2008). Since the sample has a [gold standard](../GLOSSARY.md#gold-standard), I also measured the accuracy of each system:

| | Pipeline (`distilbart-mnli-12-9`) | LLM (`qwen2.5:3b`, prompt v1) |
|---|---|---|
| Verdicts (140) | 109 (78%) | **111 (79%)** |
| Paragraphs (30) | **18 (60%)** | 13 (43%) |

Accuracy per article on the verdicts (pipeline / LLM): education 20/20, judicial authorities **14**/9, administration **15**/14, media **20**/18, culture 14/14, economic and social life **17**/16, transfrontier exchanges 9/**20**.

![Accuracy of the pipeline and of the LLM on the sample, and verdicts right in each domain](../images/llm_vs_pipeline.svg)

### Who wins the disagreements?
Of the 38 disagreements, the pipeline is right in 17, the LLM in 14, and neither in 7. I also read six of these disagreements myself, to decide which system is right. In the texts, the words that give the right domain are in bold, and the words that misled a system are in italics. In the other columns, right answers are in bold.

| | Text (shortened) | Right domain | Pipeline | LLM | Who is right, and why |
|---|---|---|---|---|---|
| (1) | "apply **bilateral and multilateral agreements with the states** in which Basque is used [...] in the fields of *culture, education* [...]" (`SpainECRML6_en_s3_v114`) | 14 | 12 | **14** | **LLM.** The text is about agreements between States (transfrontier exchanges, Article 14). The pipeline chose culture (Article 12) because of the list of fields at the end. |
| (2) | "allow, whenever a **litigant** has to appear in person before a **court**, that he or she may use Aranese in proceedings concerning *administrative* matters" (`SpainECRML6_en_s3_v641`) | 9 | **9** | 10 | **Pipeline.** The text speaks of a litigant and a court (judicial authorities, Article 9). The LLM chose administration (Article 10) because of "administrative matters". |
| (3) | "ensure that **social care facilities** such as *hospitals*, **retirement homes** and hostels offer the use of Aranese" (`SpainECRML6_en_s3_v686`) | 13 | **13** | 10 | **Pipeline.** A hospital can be seen as a public service (Article 10), so the LLM's mistake is understandable, but the Charter puts social care in economic and social life (Article 13). |
| (4) | "Several **universities** that offer **tuition** in Finnish also **teach** in Meänkieli [...]" (`SWE-3rd-ER-CM-2009-45E_s2_p164`) | 8 | **8** | 12 | **Pipeline.** The text is about university teaching (education, Article 8). The LLM chose culture (Article 12). |
| (5) | "not to deny the **validity**, as between the **parties**, of **legal documents** drawn up within the country solely because they are drafted in Meänkieli" (`SWE_8th_ER_MIN-LANG(2022)16E_s3_v87`) | 9 | 14 | **9** | **LLM.** The text is about the validity of legal documents between parties (judicial authorities, Article 9). The pipeline chose transfrontier exchanges (Article 14). |
| (6) | "The Committee of Experts observes that a systematic translation of the relevant **legal texts** into Basque [...]" (`ES-1st-ER-CM-2005-128E_s2_p491`) | 9 | 11 | 10 | **Neither.** The text is about the translation of the legal texts (judicial authorities, Article 9). The pipeline chose media (Article 11), the LLM administration (Article 10). |

Result of these six checks: pipeline 3, LLM 2, neither 1.

### Systematic patterns
- **The LLM is not fooled by a list of fields** (1): it gets all 20 transfrontier undertakings (Article 14) right, against 9 for the pipeline. But it is **more often fooled by the word "administrative"** (2): 11 of the 20 judicial verdicts (Article 9) go to administration (Article 10), against 5 for the pipeline. But these figures should be read with care: the same undertaking comes back for each language and each report, with only the name of the language changed. The 20 transfrontier verdicts of the sample are in fact only 2 different texts (undertakings 14.a and 14.b), and the 11 judicial mistakes of the LLM only 4 different texts ("a litigant [...] before a court", "the courts [...] shall conduct the proceedings", "documents and evidence", "statutory texts"). So "20 of 20" means that the LLM understands 2 sentences, not the whole of Article 14.
- **On the paragraphs, the LLM sends university and history teaching to culture** (4): 6 education paragraphs (Article 8) are classified as culture (Article 12). It also chose administration (Article 10) for 14 of the 30 paragraphs.
- **The LLM never answered `none` on the paragraphs**, even for the 2 paragraphs about no domain (it chose administration, Article 10). On the test texts, it only used `none` for texts outside the corpus ("Yes.", a cake recipe). So the extra label does not help here: it does not catch the procedural paragraphs.
- **The two systems share half of their mistakes.** The pipeline makes 43 mistakes and the LLM 46; on 22 texts, both give the same wrong domain, so about half of the mistakes of each system are shared. In 13 of these 22 shared mistakes, the wrong answer is administration (Article 10), for example 6 judicial verdicts (Article 9): both systems are pulled towards this domain. The other mistakes are different, as in (1) and (2): 14 texts are wrong only for the pipeline, 17 only for the LLM, and 7 are wrong for both but with two different answers.
- These shared mistakes also count as agreements: 22 of the 132 agreements (78%) are the same wrong answer, so a high agreement rate does not mean that the two systems are right.

## Step 4: few-shot prompt (v2)
The prompt v1 only describes the task: the model sees no example of a right answer. In this step, I add a few solved examples to the prompt ([few-shot prompting](../GLOSSARY.md#few-shot-prompting)), to see whether they correct the mistakes of Step 3.

`PROMPT_V2` in `prompts.py` is `PROMPT_V1` with three worked examples, taken from the texts the LLM got wrong in Step 3:
- `SpainECRML6_en_s3_v641`, the litigant who appears before a court "in proceedings concerning administrative matters" → `{"domain": "9"}` (v1: 10);
- `SWE-3rd-ER-CM-2009-45E_s2_p164`, the teaching of Meänkieli at university → `{"domain": "8"}` (v1: 12);
- `SWE-5th-ER-CM-2014-145E_s1_p1`, the reporting procedure of Article 15 → `{"domain": "none"}` (v1: 10).

`python llm_enrich.py --compare --prompt v2` runs the same comparison on the same 170 texts and saves `results/llm_vs_pipeline_v2.csv`.

| LLM | Agreement with the pipeline | Verdicts | Paragraphs |
|---|---|---|---|
| Prompt v1 | 132/170 (78%) | 111/140 (79%) | 13/30 (43%) |
| Prompt v2 | 132/170 (78%) | 110/140 (79%) | 15/30 (50%) |

### Did agreement change?
No: the agreement rate is exactly the same (132/170), and the accuracy hardly moves (one verdict less, two paragraphs more). Behind these stable numbers, 7 mistakes were fixed and 6 correct answers became wrong.

### Did the targeted errors get fixed? Did anything get worse?
- **Education at university: fixed.** The example itself and 2 other education paragraphs are now classified as 8.
- **"Administrative matters": not fixed.** The judicial verdicts are still 9/20, and even the text of the example, which appears word for word in the prompt, is still classified as 10. The word "administrative" is stronger than the example.
- **`none`: not fixed.** The example about the reporting procedure is still classified as 10, and the LLM still never answers `none` on the paragraphs (it now chose 10 for 17 of the 30 paragraphs).
- **Worse:** 6 texts that v1 got right are now wrong, in domains that the examples do not touch, for example "publication by regional authorities of their official documents also in Valencian" (10 → 11) or "encourage production, reproduction and dissemination of cultural works in Valencian/Catalan" (12 → 11). Adding examples changes the whole prompt, so it also moves answers far from the targeted errors; the choice and the order of few-shot examples are known to change the answers of a model (Zhao et al., 2021).

### My examples came from the documents I evaluate on. Is that a problem?
Yes. The three example texts are also in the evaluation sample, so the model can simply recognise them: one of the three fixes is the example itself, which says nothing about new texts. This is a leak from the test data into the prompt, and the result is too optimistic. The examples should come from other documents (for example other States or other reports), and the evaluation should be done on a sample that was never used to write the prompt. With 170 texts, a single run and many undertakings repeated for each language, a difference of one or two texts is not significant anyway.

## Extensions

### (a) A third prompt version: one constraint reworded
`PROMPT_V3` is `PROMPT_V1` with only one sentence changed, the constraint about `none`, because the LLM never used `none` for a paragraph of a report:

| Prompt | Constraint about `none` |
|---|---|
| v1 | If the text is about no specific domain, choose "none". |
| v3 | If the text is not about one of these seven domains, for example if it describes the reporting procedure, the work of the Committee of Experts or the general situation of a State, choose "none". |

`python llm_enrich.py --compare --prompt v3` (same 170 texts, results in `results/llm_vs_pipeline_v3.csv`):

| LLM | Agreement with the pipeline | Verdicts | Paragraphs | Answers `none` |
|---|---|---|---|---|
| Prompt v1 | 132/170 (78%) | 111/140 (79%) | 13/30 (43%) | 0 |
| Prompt v3 | 128/170 (75%) | 108/140 (77%) | 13/30 (43%) | 3 |

- The LLM now answers `none` 3 times, but not for the 2 paragraphs about the reporting procedure, which the new wording describes almost word for word: it still classifies them as administration (Article 10).
- Two of its `none` answers are short verdicts whose domain is administration (Article 10): "translation or interpretation" and "allow the use or adoption of family names in Finnish". The third one is a paragraph about general principles (reference: "7"), for which `none` is a reasonable answer.
- The change of one sentence about `none` also moved answers that have nothing to do with it: 4 education verdicts (Article 8) on adult, technical and vocational education are now classified as culture (Article 12), and only 1 verdict was fixed. In total, 10 answers changed.
- As with the labels in Week 2, a small change of wording moves the results, but not always where expected: here the agreement and the accuracy on the verdicts go down, and the targeted problem is not solved (see also Sclar et al., 2024).

### (b) Agreement per category
`python llm_enrich.py --compare` now also prints the agreement between the pipeline and the LLM (prompt v1) for each reference domain (verdicts and paragraphs together). Running it again gave exactly the same CSV as in Step 3, which confirms that temperature 0 gives the same answers.

| Reference domain | Texts | Agreement |
|---|---|---|
| 8 Education | 29 | 23 (79%) |
| 9 Judicial authorities | 25 | 17 (68%) |
| 10 Administrative authorities and public services | 26 | 23 (88%) |
| 11 Media | 20 | 18 (90%) |
| 12 Cultural activities and facilities | 21 | 19 (90%) |
| 13 Economic and social life | 24 | 20 (83%) |
| 14 Transfrontier exchanges | 20 | **9 (45%)** |
| none | 2 | 2 (100%) |
| 7 (general principles) | 3 | 1 (33%) |

- The two systems diverge most on transfrontier exchanges (Article 14, 45%), where the LLM is right and the pipeline is fooled by the list of fields, and on judicial authorities (Article 9, 68%), where it is the other way round. These are the two patterns of Step 3.
- A high agreement does not mean that the answers are right: the 2 paragraphs about no domain have 100% agreement, but both systems gave the same wrong answer (administration, Article 10).

### (c) Speed of the two systems
`time_check.py` times the two systems with `time.perf_counter()` on the same 10 documents of the sample (5 verdicts and 5 paragraphs), after loading the models and classifying one text, so that the loading time is not counted. Two runs gave almost the same times:

| System | Hardware | Time for 10 documents | Documents per second |
|---|---|---|---|
| Pipeline (`distilbart-mnli-12-9`) | CPU (my `venv` has the CPU version of torch) | 10.3 to 10.7 s | 0.95 |
| LLM (`qwen2.5:3b`, Ollama) | GPU (RTX 2070 SUPER, Ollama uses it automatically) | 4.1 to 4.2 s | 2.4 |

- The LLM is about 2.5 times faster here, but the comparison is not fair: Ollama runs the LLM on my GPU, while the pipeline runs on my CPU. In Week 2 (extension (e)), the same pipeline on the same GPU took 0.19 s per text, about 5 documents per second, so on the same hardware the pipeline would be about twice as fast as the LLM.
- The pipeline compares the text with each of the 7 labels (7 inferences per text), while the LLM writes only a few tokens (`{"domain": "8"}`), which explains why a 3-billion-parameter model is not much slower than a much smaller one.

### (d) `format=` with a JSON schema
`python llm_enrich.py --schema` gives Ollama a JSON schema instead of `format="json"`: an object with a single key `domain`, whose value must be one of `8` to `14` or `none` (`"enum"`). To see the difference, I repeated the test that made the function fail in Step 2: `qwen2.5:1.5b`, temperature 1.5, the four test texts, 5 runs each (20 calls of `llm_classify`).

| Format | Valid at the first attempt | Valid after a retry | `unknown` (no valid answer after 2 retries) |
|---|---|---|---|
| `format="json"` | 17 of 20 | 1 | 2 |
| `format=` JSON schema | **20 of 20** | 0 | **0** |

- `format="json"` only guarantees that the answer is valid JSON. The model can still write another value than a key: here `{"domain": "cultural activities and facilities"}` or `{"domain": "education"}`, the name of the domain instead of its number. Such an answer is valid JSON but not a valid answer, so my function has to check it and ask again. This test also showed a retry that worked: an invalid first answer, then a valid one.
- A JSON schema also constrains the content: the key `domain` must be present, and its value can only be one of the 8 allowed strings. Ollama constrains the generation, so the model cannot produce anything else. With the schema, the 20 answers were valid at the first attempt.
- The schema guarantees the format, not the right answer: with the small model and a high temperature, the domains are still mostly wrong (10 for 10 of the 20 answers).
