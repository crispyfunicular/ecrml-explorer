# Week 2 notes

> **In short**
>
> **Task:** first Hugging Face models (tokenizer, pipeline, model card), then zero-shot classification of the [domain](../GLOSSARY.md#domain) of each text (Articles 8 to 14 of the [European Charter for Regional or Minority Languages](https://www.coe.int/en/web/european-charter-regional-or-minority-languages)).
>
> | Model | Verdicts (140) | Paragraphs (30) | Time per text, my CPU | Time per text, lab GPU |
> |---|:---:|:---:|:---:|:---:|
> | `distilbart-mnli-12-1` | 72% | 53% | 0.65 s | 0.03 s |
> | `distilbart-mnli-12-9` (kept) | **78%** | **60%** | 1.29 s | 0.04 s |
>
> - **Rare words are split:** "Meänkieli" gives 3 tokens, so there are always at least as many tokens as words.
> - **`truncation=True` is needed** (88 documents are longer than 512 tokens), but the cut is silent, and the conclusion is often at the end of a paragraph.
> - **The model card is incomplete:** no license, and training data in everyday English (MNLI).
> - **Typical mistakes:** a legal word read in its everyday meaning ("administrative matters" → administration), or a list of topics that hides the real subject (transfrontier → culture).
> - **The official titles of the articles are the best labels:** +6 points, as much as the bigger model, for free.
> - **The lab GPU is about 30 times faster than my CPU:** the whole corpus in 35 minutes instead of 18 hours.
>
> Details: [Step 1](#step-1-tokenizer) · [Step 2](#step-2-pipeline-and-truncation) · [Model card](#model-card-of-the-step-3-checkpoint) · [Step 3](#step-3-zero-shot-classification-of-the-domain) · [Extensions](#extensions)

## Step 1: tokenizer

### A. Which of my corpus words got split into pieces, and why?

| Word in the corpus | Tokens | Number of tokens |
|---|---|---|
| Meänkieli | `mean` `##kie` `##li` | 3 |
| Foral | `for` `##al` | 2 |
| pre-school | `pre` `-` `school` | 3 |
| Basque | `basque` | 1 |
| Navarre | `navarre` | 1 |
| undertaking | `undertaking` | 1 |

"Meänkieli" and "Foral" were split, "pre-school" was cut at the hyphen, while "Basque", "Navarre" and "undertaking" stayed whole. I think the names of minority languages and the legal words of Spanish regions are too rare in the English texts the tokenizer was built on (Wikipedia and books) to have their own [token](../GLOSSARY.md#token), so they are cut into frequent pieces. The model is uncased, so it also removes the accent (ä becomes a), and the first piece of "Meänkieli" is the English word "mean", which has nothing to do with the language.

### B. Why is the number of tokens higher than the number of words?

Rare words are cut into several tokens, and punctuation becomes a separate token: "pre-school" gives three tokens (`pre`, `-`, `school`), and the final full stop is a token too. This is why the sentence "Make available pre-school education in Meänkieli." has 6 words but 11 tokens. The sentence "The Committee of Experts considers this undertaking partly fulfilled." only goes from 9 words to 10 tokens (the extra token is the full stop), because all its words are common.

With $n_{\text{words}}$ the number of **words**, $k$ the number of **tokens** and $n$ the number of **characters**, the relation is:

$$n_{\text{words}} \le k \ll n$$

| Sentence | $n_{\text{words}}$ | $k$ | $n$ |
|---|---|---|---|
| "Make available pre-school education in Meänkieli." | 6 | 11 | 49 |
| "The Committee of Experts considers this undertaking partly fulfilled." | 9 | 10 | 69 |

$k$ cannot be lower than $n_{\text{words}}$, because the tokenizer first separates the words at the spaces, then can only cut a word into smaller pieces ([subwords](../GLOSSARY.md#subword), hyphen, punctuation), never join two words. $k = n_{\text{words}}$ only if every word is in the vocabulary and there is no punctuation. And $k \ll n$ because most tokens contain several characters.

### C. Why is the number of tokens different from the number of ids?

There are always two more ids than tokens. `tokenizer.encode()` adds two special tokens that `tokenizer.tokenize()` does not show: `[CLS]` (id 101) at the beginning and `[SEP]` (id 102) at the end, which mark the start and the end of the text for the model.

## Step 2: pipeline and truncation

### Why should we include `truncation=True` or not?

The model can only read 512 tokens, and 88 documents of my corpus are longer. I tested the longest paragraph (`HU-2nd-ER-CM-2004-99E_s4_p1`, 1,516 words, 1,772 tokens): without `truncation=True`, the script stops with an error (`RuntimeError: The size of tensor a (1772) must match the size of tensor b (512)`); with it, the model reads only the first 512 tokens and still gives a very confident answer (NEGATIVE, 0.994), with no warning that two thirds of the text were ignored.

So I include it, because **otherwise the script cannot run on the whole corpus, but the cut is silent and the end of a paragraph is often where the [Committee of Experts](../GLOSSARY.md#committee-of-experts) gives its conclusion**. For a real analysis, the long paragraphs should be split into pieces that are each classified; the parameter is not needed for the [verdicts](../GLOSSARY.md#verdict), which are always short.

For example, in this paragraph of the second report on Sweden (`SWE-2nd-ER-CM-2006-131E_s2_p163`), the new verdict only comes in the last sentence:

> 172. In its first evaluation report (see paragraph 197), the Committee of Experts considered this undertaking formally fulfilled, owing to a lack of implementation of existing legislation. It encouraged the Swedish authorities to take measures to improve the accessibility of technical and vocational education in Finnish. No relevant measures were reported by the authorities in the present monitoring round. The Committee of Experts has received no evidence of technical and vocational education taking place in Finnish in practice. **The Committee of Experts considers, therefore, that this undertaking is not fulfilled.**

This paragraph is short (90 words), so the model reads it entirely, but in a longer one with the same structure, a cut before the last sentence would keep only the verdict of the previous report ("formally fulfilled"), which is no longer true.

## Model card of the Step 3 checkpoint
Checkpoint: [`valhalla/distilbart-mnli-12-9`](https://huggingface.co/valhalla/distilbart-mnli-12-9) ([zero-shot classification](../GLOSSARY.md#zero-shot-classification))

### 1. Who uploaded it, and what base model was it built from?
- It was uploaded by the user account `valhalla` (Suraj Patil, according to the GitHub repository linked in the card), and not by a big lab.
- Base model: [`facebook/bart-large-mnli`](https://huggingface.co/facebook/bart-large-mnli), a BART model (Lewis et al., 2020a) fine-tuned on MNLI. It is a **distilled version**: the author copied alternating layers of the base model and fine-tuned the result again on the same data. The `config.json` shows 12 encoder layers and 9 decoder layers (the base model has 12 and 12).

### 2. What data was it fine-tuned on? Is that data similar to my corpus?
- It was fine-tuned on MNLI (MultiNLI): 433,000 English sentence pairs written by crowd workers, each labelled *entailment*, *neutral* or *contradiction*.
- The card does not say which kinds of texts MNLI contains. According to the [MultiNLI paper](https://aclanthology.org/N18-1101/) (Williams et al., 2018), the training sentences come from fiction, government documents, the Slate magazine, telephone conversations and travel guides.
- This is *very* different from my corpus: legal monitoring reports of an international treaty, with technical words ("undertaking", "formally fulfilled") and names of minority languages and regions (Meänkieli, Aranese, Foral Community of Navarre). The model knows whether one everyday English sentence implies another, but not the structure of the Charter. This mismatch explains some Step 3 mistakes, for example place names in Catalan classified as "recognition and promotion of the language" instead of "administrative authorities" (Article 10).

### 3. What is its license? Could I ship it in a commercial product?
- The card declares no license: there is no `license` field in its metadata.
- The base model `facebook/bart-large-mnli` is under the [MIT license](https://mit-license.org/), and the MNLI data is under mixed licenses ([CC-BY-3.0](https://creativecommons.org/licenses/by/3.0/deed.en), [CC-BY-SA-3.0](https://creativecommons.org/licenses/by-sa/3.0/deed.en), MIT and "other").
- Without a license, no right of reuse is granted, even though the base model is permissive: in most countries ([Berne Convention](https://www.wipo.int/en/web/treaties/ip/berne/index)), a work is protected automatically, without any registration, and only its author can authorise its reuse. Whether model weights are a protected work at all is still an open legal question. I do not aim to make money from this project, but if I shipped the model in a commercial product, I would first have to ask the author to clarify the license.

### 4. One limitation the card mentions
The card is incomplete. It does not document:
- any license;
- intended uses or uses to avoid;
- biases or limitations;
- how well the model does zero-shot classification, although this is its pipeline tag. It is only evaluated on MNLI itself (89.56% matched accuracy, against 89.9% for the base model);
- the language. English is only implicit.

The only limitation the card shows (indirectly, in its table) is the **loss of accuracy caused by distillation**. The card also compares four sizes (12-1, 12-3, 12-6, 12-9): 12-1 is the smallest and the least accurate (87.08%), and 12-9 is almost as good as the base model (89.56%). I tested the four sizes on my corpus and chose 12-9 (see extension (e) below).

## Step 3: zero-shot classification of the domain
- Task: for each text, choose the [domain](../GLOSSARY.md#domain) of the Charter it is about, among the seven articles of [Part III](../GLOSSARY.md#part-ii-and-part-iii): 8 education, 9 judicial authorities, 10 administrative authorities and public services, 11 media, 12 cultural activities and facilities, 13 economic and social life, 14 transfrontier exchanges. Article 7 (objectives and principles) is not a label: in my first tests, it attracted most of the mistakes, because it sums up all the other domains.
- Model: `valhalla/distilbart-mnli-12-9`, in `enrich_corpus.py`. The function `classify_domain(text)` returns the domain, its label and the score, so the web interface can import it later.
- Sample (Spain and Sweden), saved in `results/domain_sample.csv`:
  - 140 verdicts, 20 per article. Their domain is their article, so the [reference](../GLOSSARY.md#gold-standard) is automatic.
  - 30 paragraphs, annotated by hand in `results/paragraph_domains.csv`. For the unclear cases, I looked for the heading above the paragraph in the original report ("Article 13 - Economic and social life", "Paragraph 2"). The reference is the domain the text is about, not the [article it is filed under](../GLOSSARY.md#heading-article): the teaching of Yiddish in Sweden is filed under Article 7 (Yiddish is only covered by Part II), but its domain is education (8). A paragraph about the general principles gets "7", and a paragraph about no domain (procedure, background) gets "none".
- Results (labels = titles of the articles in the Charter):

| | Accuracy |
|---|---|
| Verdicts | 109/140 (78%) |
| Paragraphs | 18/30 (60%) |

- Accuracy per article on the verdicts: education 20/20, media 20/20, economic and social life 17/20, administration 15/20, culture 14/20, judicial authorities 14/20, transfrontier exchanges 9/20.
- Main mistakes: transfrontier undertakings classified as culture (11 of 20), judicial undertakings classified as administration (5 of 20), and the translation services of Article 12 classified as economic and social life (4 of 20). On the paragraphs, "administration" attracts most of the mistakes (8 of 12). 5 of the 12 mistakes cannot be avoided: their reference is "7" or "none", which are not labels.
- The paragraphs are harder than the verdicts: they are longer, they often deal with several topics, and they use the vocabulary of the reports, which is far from the everyday English of MNLI.
- The score is a useful signal: 0.61 on average for the right answers, 0.37 for the wrong ones. A low score can show the texts to check by hand first.

### Error analysis: four mistakes of the model
1. **A topic listed in the text wins over the real subject.** `SpainECRML6_en_s3_v114` (reference: 14, transfrontier exchanges; model: 12, culture, score 0.56): "apply bilateral and multilateral agreements with the states in which Basque is used [...] to foster contacts [...] in the fields of culture, education, information, vocational training and permanent education". The subject is the agreements between States, but the text ends with a list of fields, and "culture" comes first. This explains all the mistakes on Article 14: the 11 undertakings 14.a, which end with this list, are all classified as culture, and the 9 undertakings 14.b ("facilitate and/or promote co-operation across borders"), which have no list, are all right. These mistakes have a high score (0.42 to 0.56), so a low score would not catch them. The sample of Article 14 is in fact made of these two texts only, repeated for each language, so this result says more about two sentences than about the whole article.
2. **A legal word read in its everyday meaning.** `SpainECRML6_en_s3_v67` (reference: 9, judicial authorities; model: 10, administration, score 0.28): "allow documents and evidence to be produced in Basque in proceedings concerning administrative matters". The text is about courts ("evidence", "proceedings"), but "administrative matters" means cases judged by administrative courts. The model sees "administrative" and chooses administration. The 4 other judicial mistakes are the same undertaking, "make available in [language] the most important national statutory texts": nothing in it mentions a court, so the model also sends it to administration.
3. **The same mistake on a paragraph.** `ES-3rd-ER-CM-2012-111E_s3_p97` (reference: 8, education; model: 10, administration, score 0.31): the new statutes of the University of Oviedo are "approved by the Government of the Principality of Asturias", and the university must promote Asturian "within its administrative framework". The paragraph is about a university, but the words "Government" and "administrative" are stronger for the model.
4. **A label chosen by default.** `ES-4th-ER-CM-2015-147E_s4_p640` (reference: 13, economic and social life; model: 10, administration, score 0.28): "The Committee of Experts is not in a position to conclude on the fulfilment of this undertaking and asks the authorities to provide more specific information in the following periodical report." Only the heading above it in the report gives its domain; the text itself has none. The score is low: no label really fits for the model, and "administration" wins by a small margin, probably because of "authorities". "Administration" is chosen in 8 of the 12 paragraph mistakes, and 10 of the 12 mistakes have a score under 0.32, which supports the idea of checking the low scores by hand.

### Why this model, if its training data is so different from my corpus?
- I had no labelled data, so I needed a zero-shot model. Zero-shot classification turns each label into a question of [natural language inference, or NLI](../GLOSSARY.md#natural-language-inference-nli) ("does this text entail 'This text is about education'?"; Yin et al., 2019), so it needs a model fine-tuned on an NLI dataset such as MNLI, and these datasets are in everyday English.
- Models trained on legal texts exist (for example LEGAL-BERT; Chalkidis et al., 2020), but they are not fine-tuned on NLI, so they cannot be used for zero-shot classification as they are.
- The model is small and fast enough for a CPU, and it was suggested for this task. Its scores (78% and 60%) are a baseline: they show what a general model does on legal texts, so that later methods can be compared with it.
- In fact, my corpus does contain labelled data, but only for one kind of text: each of the 11,022 *verdicts* of Articles 8 to 14 has the article of its [undertaking](../GLOSSARY.md#undertaking), so its domain (3,912 different undertaking texts, because the same wording comes back for each language and each report). A supervised classifier (TF-IDF and logistic regression, or a fine-tuned model) could be trained on the undertakings and learn the vocabulary of the reports. It would still need to be tested on paragraphs, which are longer and less formulaic than the undertakings. This is the trade-off of zero-shot classification: no labelled data needed, but no knowledge of the domain. Here, the labels are free, but only for the undertakings.

## Extensions

### (a) A second pipeline: named entity recognition
`ner_check.py` runs `dslim/bert-base-NER` on the 30 annotated paragraphs.
- It finds places (Sweden, Galicia, Valencian Community), bodies (General State Administration, Kommunförbundet Norrbotten, Ministry of Education, universities) and, as MISC, names of languages (Sami, Basque, Catalan, Galician, Yiddish).
- Useful for the project: paragraphs have no language field, and the map needs the [territory](../GLOSSARY.md#territory) (Spain is evaluated per autonomous community). NER could fill both.
- Problems: rare names are cut into pieces ("Meänkieli" gives `Me`, `##nk`, `##nkiel`; "Asturian" gives `As` + `##turian`), OCR errors become names ("Ali" for "All" is an ORG), and "Committee of Experts" (23 times) fills the ORG list without telling anything.

### (b) Three wordings of the zero-shot labels
`label_test.py` runs the first model I used (`valhalla/distilbart-mnli-12-1`) on the same sample with three wordings of the same seven domains (scores in `results/label_wordings.csv`):

| Wording | Verdicts | Paragraphs |
|---|---|---|
| Titles of the articles in the Charter ("education", "judicial authorities"...) | **72%** | **53%** |
| Descriptions with examples ("schools, teachers, universities and language courses"...) | 69% | 50% |
| Everyday words ("teaching and schools", "television, radio and newspapers"...) | 66% | 43% |

The official titles are the best, and they are also the easiest to justify, so `enrich_corpus.py` now uses them. The wording also moves the mistakes: with the everyday words, media was the weakest domain (5/20) and transfrontier exchanges one of the best; with the official titles, it is the other way round (media 20/20, transfrontier exchanges 9/20).

### (c) Uncased and cased tokenizers
`tokenizer_compare.py` compares `distilbert-base-uncased` and `bert-base-cased` on five sentences of the corpus.
- The cased tokenizer keeps capitals and accents (`Catalan`, `Community`, `Umeå`). Capitals matter for NER: "Committee" with a capital is a body, "committee" is a common word. This is why NER models are usually built on cased models, like `dslim/bert-base-NER` (built on `bert-base-cased`).
- But the cased vocabulary is smaller (28,996 against 30,522), and every word exists in several forms (with and without a capital), so rare words are cut into more pieces: "Meänkieli" gives 5 pieces (`Me ##ä ##nk ##iel ##i`) instead of 3, and even "Experts" is cut (`Ex ##pert ##s`). This explains the broken names in extension (a).

### (d) Preview of Week 3: the local LLM on the same task
`llm_domain_check.py` asks the Ollama model to choose the domain of the first 5 annotated paragraphs whose reference is one of the seven domains (same seven domains, answer with the number only).

| | 5 paragraphs | 25 paragraphs |
|---|---|---|
| `qwen2.5:1.5b` | **5/5** | 16 to 18/25 (three runs) |
| `qwen2.5:3b` | **5/5** | **18 to 19/25** (four runs) |
| zero-shot pipeline, `distilbart-mnli-12-1` | 4/5 | 16/25 |
| zero-shot pipeline, `distilbart-mnli-12-9` | **5/5** | 18/25 |

- With 12-1, the LLM won by a small margin. With 12-9, the pipeline is as good as the LLM on 25 paragraphs, and 5 documents are too few to conclude.
- The LLM does not always give the same answer: the same command gave between 16 and 18 with the 1.5b model, 18 or 19 with the 3b model. The pipeline always gives the same answer.
- The LLM is slower, but it can also be asked to explain its answer, which will be useful in Week 3 to extract the verdicts of the older reports.

### (e) The four sizes of the Step 3 model
The model card compares four versions (12 encoder layers and 1, 3, 6 or 9 decoder layers), but only on MNLI. `model_compare.py` tests them on my sample, with the same labels as `enrich_corpus.py` (scores in `results/model_sizes.csv`):

| Model | Size | MNLI accuracy (card) | Verdicts (140) | Paragraphs (30) |
|---|---|---|---|---|
| `distilbart-mnli-12-1` | 0.89 GB | 87.08% | 72% | 53% |
| `distilbart-mnli-12-3` | 1.02 GB | 88.10% | 70% | 57% |
| `distilbart-mnli-12-6` | 1.23 GB | 89.19% | 75% | **60%** |
| `distilbart-mnli-12-9` | 1.43 GB | **89.56%** | **78%** | **60%** |

- The larger versions are better on my corpus too, but the gain is small: from 72% to 78% on the verdicts (101 to 109 correct answers), and from 53% to 60% on the paragraphs, which is only 2 more paragraphs out of 30, too few to conclude.

I ran the same script on four machines: the CPU and the GPU of my computer, and the CPU and the GPU of the MoDyCo lab server. Time per text, in seconds (the loading of the model is not counted):

| Machine | Hardware | 12-1 | 12-3 | 12-6 | 12-9 | Whole corpus with 12-9 (50,177 documents) |
|---|---|---|---|---|---|---|
| Local CPU | AMD Ryzen 9 3900X, 12 cores, 32 GB of RAM | 0.65 | 0.80 | 1.00 | 1.29 | about 18 hours |
| Local GPU | NVIDIA GeForce RTX 2070 SUPER, 8 GB | 0.13 | 0.14 | 0.16 | 0.19 | about 2 hours 40 minutes |
| Remote CPU | Intel Xeon w5-2465X, 16 cores, 125 GB of RAM | 0.19 | 0.22 | 0.28 | 0.36 | about 5 hours |
| Remote GPU | NVIDIA RTX 5000 Ada, 32 GB | **0.03** | **0.03** | **0.04** | **0.04** | **about 35 minutes** |

(scores and times in `results/model_sizes.csv`, `results/model_sizes_local_gpu.csv`, `results/model_sizes_remote_cpu.csv` and `results/model_sizes_remote_gpu.csv`)

- **The accuracy is exactly the same on the four machines; only the time changes.**
- On a CPU, 12-9 is twice as slow as 12-1. **On a GPU, the size of the model matters much less**: on the remote GPU, 12-9 is almost as fast as 12-1. So with a GPU, speed is no longer a reason to choose a smaller model.
- **The remote GPU is about 30 times faster than my CPU**. Classifying the whole corpus becomes a matter of minutes instead of a night.
- My `venv` has the CPU version of torch, so all my other scripts ran on the CPU, even though my computer has a GPU. For the local GPU test, I used a separate environment with the CUDA version of torch.
- The texts are classified one at a time. Sending them in batches would probably make the GPUs even faster.
- The versions are not exactly the same on the server (torch 2.14.1 and transformers 5.20.2, against torch 2.15.0 and transformers 5.27.0 on my computer), so the times are comparable, but not measured in identical conditions.
- The four versions share the **same limitations**: the same training data (MNLI, everyday English), and no license on their cards.
- The gain from the model size (+6 points on the verdicts) is about the same as the gain from the wording of the labels (+6 points, extension (b)), and changing the labels costs nothing.
- **I now use 12-9 in `enrich_corpus.py` (Step 3 above): on the sample, the extra time on my CPU (about 4 minutes instead of 2) is not a problem, and on a GPU it almost disappears.**

