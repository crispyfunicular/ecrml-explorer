# Glossary

This glossary defines the legal and technical words used in this repository ([README](README.md), [dataset card](DATASET_CARD.md), notes), with an example from the corpus for each. Some words have a legal meaning and a different meaning in the corpus (*paragraph*, *verdict*): both are given.

- [The Charter and its monitoring](#the-charter-and-its-monitoring): [Charter](#charter), [State Party](#state-party), [ratification](#ratification), [Part II and Part III](#part-ii-and-part-iii), [article](#article), [paragraph](#paragraph), [undertaking](#undertaking), [domain](#domain), [Committee of Experts](#committee-of-experts), [Committee of Ministers](#committee-of-ministers), [periodical report](#periodical-report), [on-the-spot visit](#on-the-spot-visit), [evaluation report](#evaluation-report), [recommendation](#recommendation), [monitoring cycle](#monitoring-cycle)
- [Verdicts](#verdicts): [verdict](#verdict), [verdict values](#verdict-values), [trend](#trend)
- [Languages and territories](#languages-and-territories): [regional or minority language](#regional-or-minority-language), [territory](#territory), [non-territorial language](#non-territorial-language)
- [The corpus](#the-corpus): [HUDOC-ECRML](#hudoc-ecrml), [document](#document), [`doc_id`](#doc_id), [heading article](#heading-article)
- [Natural language processing](#natural-language-processing): [token](#token), [subword](#subword), [zero-shot classification](#zero-shot-classification), [few-shot prompting](#few-shot-prompting), [natural language inference (NLI)](#natural-language-inference-nli), [gold standard](#gold-standard)

## The Charter and its monitoring

### Charter
The [European Charter for Regional or Minority Languages](https://www.coe.int/en/web/european-charter-regional-or-minority-languages) (ECRML), a treaty of the Council of Europe ([CETS No. 148](https://www.coe.int/en/web/conventions/full-list?module=treaty-detail&treatynum=148)), opened for signature on 5 November 1992 and in force since 1 March 1998. It protects and promotes regional or minority languages as part of the cultural heritage of Europe. It sets obligations for the [States Parties](#state-party), which choose part of them (their [undertakings](#undertaking)). Its preamble describes "the right to use a regional or minority language in private and public life" as "an inalienable right". The Explanatory Report of the Charter (Council of Europe, 1992) explains each provision; for commentaries of the Charter and of the practice of the Committee of Experts, see Woehrling (2005) and Nogueira López et al. (2012).

*Example*: "Sweden signed and ratified the Charter on 9 February 2000. The Charter entered into force in Sweden on 1 June 2000." (`SWE-7th-ER-CM-2020-133E_s2_p0`)

### State Party
A State that has [ratified](#ratification) the Charter and is therefore bound by it. My corpus covers 25 States Parties.

*Example*: Spain, Sweden, Norway. France has signed the Charter but not ratified it, so it is not a State Party and has no report.

### Ratification
The act by which a State agrees to be bound by the Charter. In its instrument of ratification, the State lists the languages it protects and, for each language covered by [Part III](#part-ii-and-part-iii), the [paragraphs](#paragraph) it chooses to apply (its [undertakings](#undertaking)).

*Example*: "Sweden declared at the time of ratification that Sami, Finnish and Meänkieli are regional or minority languages, protected under Parts II and III of the Charter. It also identified Romani Chib and Yiddish as non-territorial languages spoken in Sweden, protected under Part II of the Charter." (`SWE-7th-ER-CM-2020-133E_s2_p0`)

### Part II and Part III
The two levels of protection of the Charter.
- **Part II**, "Objectives and principles pursued in accordance with Article 2, paragraph 1" (Article 7), applies to all the regional or minority languages of a State: general principles such as the recognition of the language or the resolute action to promote it.
- **Part III**, "Measures to promote the use of regional or minority languages in public life in accordance with the undertakings entered into under Article 2, paragraph 2" (Articles 8 to 14), contains precise measures in seven [domains](#domain). It applies only to the languages the State names at [ratification](#ratification), and only to the paragraphs it chooses. Article 2, paragraph 2: "In respect of each language specified at the time of ratification, acceptance or approval, in accordance with Article 3, each Party undertakes to apply a minimum of thirty-five paragraphs or sub-paragraphs chosen from among the provisions of Part III of the Charter, including at least three chosen from each of the Articles 8 and 12 and one from each of the Articles 9, 10, 11 and 13."

*Example*: in Sweden, Finnish is covered by Parts II and III, so its verdict table has rows for Article 7 and for Articles 8 to 14. Yiddish is covered by Part II only, so everything about Yiddish, even education, is evaluated under Article 7.

### Article
A numbered provision of the Charter. Articles are divided into [paragraphs](#paragraph) (1, 2...), sub-paragraphs (a, b...) and, in some articles, options (i, ii, iii, iv) among which the State chooses one. In the corpus, the field `article` gives this position in a short form.

*Example*: `8.1.aiii` = Article 8 (education), paragraph 1, sub-paragraph a (pre-school education), option iii: "make available pre-school education in Meänkieli or a substantial part of pre-school education in Meänkieli at least to those pupils whose families so request and whose number is considered sufficient" (`SWE_8th_ER_MIN-LANG(2022)16E_s3_v69`).

### Paragraph
Two meanings:
1. **Legal**: a numbered subdivision of an [article](#article) of the Charter. *Example*: Article 10, paragraph 2 (local and regional authorities), written `10.2` in the corpus.
2. **Corpus**: one of the two types of [documents](#document): a paragraph of an evaluation report, of at least 30 words. *Example*: `SWE-2nd-ER-CM-2006-131E_s2_p163`, a paragraph of the second report on Sweden about technical and vocational education in Finnish.

### Undertaking
A provision of the Charter that a State has chosen to apply to a given language: in practice, one [paragraph](#paragraph) or sub-paragraph of [Part III](#part-ii-and-part-iii) (or of Article 7), applied to one language. It is the unit that the [Committee of Experts](#committee-of-experts) evaluates, and that receives a [verdict](#verdict).

*Example*: Sweden, Meänkieli, Article 8.1.aiii: "make available pre-school education in Meänkieli [...]".

### Domain
In this project, the field of public life that a text is about. The seven domains are the titles of Articles 8 to 14: 8 education, 9 judicial authorities, 10 administrative authorities and public services, 11 media, 12 cultural activities and facilities, 13 economic and social life, 14 transfrontier exchanges. The domain is the label of the [zero-shot classification](#zero-shot-classification) of Week 2.

*Example*: the paragraph about the teaching of Yiddish in Sweden is filed under Article 7 (Yiddish is only covered by Part II), but its domain is education (8).

### Committee of Experts
The body that monitors the Charter. It is made of independent experts, one for each [State Party](#state-party), appointed by the [Committee of Ministers](#committee-of-ministers). It reads the [periodical reports](#periodical-report), visits the States and writes the [evaluation reports](#evaluation-report). It is not a court: its conclusions are not legally binding. Article 17, paragraph 1: "The committee of experts shall be composed of one member per Party, appointed by the Committee of Ministers from a list of individuals of the highest integrity and recognised competence in the matters dealt with in the Charter, who shall be nominated by the Party concerned." Its members are appointed for six years and can be reappointed (Article 17, paragraph 2).

*Example*: "The Committee of Experts considers this undertaking partly fulfilled."

### Committee of Ministers
The decision-making body of the Council of Europe, made of the ministers for foreign affairs of the member States (or their representatives). For the Charter, it adopts the [recommendations](#recommendation) to each State, on the basis of the evaluation report.

*Example*: "The Committee of Ministers invites the Norwegian authorities to submit the information on the implementation of the recommendations for immediate action by 1 January 2028 and the next periodical report by 1 July 2030." (`Norway_ECRML9_EN_s4_p5`)

### Periodical report
The report in which a State Party explains how it applies the Charter. According to Article 15, paragraph 1, "the first report shall be presented within the year following the entry into force of the Charter with respect to the Party concerned, the other reports at three-yearly intervals after the first report"; since a decision of the Committee of Ministers in November 2018, it is due every five years. It is written by the State, not by the Committee of Experts, and it is not in my corpus.

*Example*: "Article 15, paragraph 1 of the Charter requires States Parties to submit three-yearly reports in a form prescribed by the Committee of Ministers. The Swedish authorities presented their second periodical report to the Secretary General of the Council of Europe on 30 June 2004." (`SWE-2nd-ER-CM-2006-131E_s1_p2`)

### On-the-spot visit
The visit of a delegation of the Committee of Experts to the State, during which it meets the authorities and the representatives of the speakers. It completes the information of the [periodical report](#periodical-report).

*Example*: "[...] statements made by representatives of the speakers of the minority languages during the on-the-spot visit (9-11 October 2019) [...]" (`SWE-7th-ER-CM-2020-133E_s2_p3`)

### Evaluation report
The report of the [Committee of Experts](#committee-of-experts) on one State for one [monitoring cycle](#monitoring-cycle). It analyses each [undertaking](#undertaking), gives a [verdict](#verdict) on it, and proposes [recommendations](#recommendation). My corpus is made of these reports (148 reports).

*Example*: the *Eighth evaluation report on Sweden* (2022), reference MIN-LANG(2022)16.

### Recommendation
A text adopted by the [Committee of Ministers](#committee-of-ministers) and addressed to a State (Article 16, paragraph 4), on the proposal of the Committee of Experts, which asks the State to improve the application of the Charter. Article 16, paragraph 4: the report of the Committee of Experts "shall contain in particular the proposals of the committee of experts to the Committee of Ministers for the preparation of such recommendations of the latter body to one or more of the Parties as may be required". Since the reform of 2018, the most urgent ones are "recommendations for immediate action", on which the State reports halfway through the cycle. The evaluation reports also contain recommendations of the Committee of Experts itself.

*Example*: "The Committee of Experts [...] proposes on the basis of the information contained in this report, that the Committee of Ministers makes the following recommendations to Bosnia and Herzegovina." (`Bosnia and Herzegovina_ECRML4_EN_s4_p1`)

### Monitoring cycle
One round of monitoring: [periodical report](#periodical-report) of the State, [on-the-spot visit](#on-the-spot-visit), [evaluation report](#evaluation-report) of the Committee of Experts, then [recommendation](#recommendation) of the Committee of Ministers. Cycles are numbered for each State separately, so the same number does not mean the same period.

*Example*: the 5th cycle of Spain ended in 2019, the 5th cycle of Austria in 2023 (field `cycle`).

## Verdicts

### Verdict
Two meanings:
1. **Legal**: the conclusion of the [Committee of Experts](#committee-of-experts) on one [undertaking](#undertaking) for one language: is the State doing what it promised? The reports do not use the word "verdict"; they write "the Committee of Experts considers this undertaking fulfilled". It is not a court decision.
2. **Corpus**: one of the two types of [documents](#document): one row of a verdict table, in the reports adopted since 2017, with the fields `language`, `article`, `undertaking`, `verdict` and `trend`.

*Example*: Sweden, Meänkieli, 8.1.aiii, partly fulfilled, no change (`SWE_8th_ER_MIN-LANG(2022)16E_s3_v69`).

### Verdict values
The five possible [verdicts](#verdict), as written in the tables and in the field `verdict`:

| Verdict | Meaning | Example (8th report on Sweden, 2022) |
|---|---|---|
| fulfilled | The State does what it promised, in law and in practice | Meänkieli, 7.1.a, recognition of Meänkieli as an expression of cultural wealth |
| partly fulfilled | The State does only part of it (for example, in some schools or territories only) | Meänkieli, 8.1.aiii, pre-school education (`..._s3_v69`) |
| formally fulfilled | The law exists, but it is not applied, or hardly, in practice | Finnish, 8.1.g, teaching of the history and the culture reflected by Finnish (`..._s3_v18`) |
| not fulfilled | The State does not do what it promised | Finnish, 8.1.biv, primary education in Finnish (`..._s3_v13`) |
| no conclusion | The Committee did not have enough information to decide | Finnish, 9.1.aii, right of the accused to use Finnish in criminal proceedings (`..._s3_v22`) |

### Trend
The change of the [verdict](#verdict) since the previous [evaluation report](#evaluation-report), shown by a symbol in the verdict tables and saved in the field `trend`: ↗ improvement, ↙ deterioration, = no change, x first evaluation.

*Example*: Finnish, 8.1.biv (primary education): not fulfilled, ↙ deterioration (`SWE_8th_ER_MIN-LANG(2022)16E_s3_v13`).

## Languages and territories

### Regional or minority language
A language traditionally used in a given territory of a State by a group smaller than the rest of the population, and different from the official language(s). Article 1.a: "'regional or minority languages' means languages that are: i traditionally used within a given territory of a State by nationals of that State who form a group numerically smaller than the rest of the State's population; and ii different from the official language(s) of that State; it does not include either dialects of the official language(s) of the State or the languages of migrants".

*Example*: "The Committee of Experts recalls that Article 1.a of the Charter defines regional or minority languages as languages that are traditionally used within a given territory of a State by nationals of that State (who form a group numerically smaller than the rest of the State's population) and that are different from the official language(s) of that State." (`SLO-2nd-ER-CM-2007-90E_s1_p12`)

### Territory
The geographical area where a regional or minority language is used by enough people to justify the measures of the Charter. Article 1.b: "'territory in which the regional or minority language is used' means the geographical area in which the said language is the mode of expression of a number of people justifying the adoption of the various protective and promotional measures provided for in this Charter".

In some States (Spain, Germany, Switzerland), the same language is applied and evaluated separately in each territory, so the field `language` of the corpus contains a language *and* a territory.

*Example*: "Catalan in Catalonia" and "Catalan in Aragon" are two different units in the reports on Spain.

### Non-territorial language
A language traditionally used in the State, but which cannot be linked to a particular area of it. Article 1.c: "'non-territorial languages' means languages used by nationals of the State which differ from the language or languages used by the rest of the State's population but which, although traditionally used within the territory of the State, cannot be identified with a particular area thereof."

Part III is made for languages linked to a territory, so these languages are covered by Part II, with some flexibility. Article 7, paragraph 5: "The Parties undertake to apply, mutatis mutandis, the principles listed in paragraphs 1 to 4 above to non-territorial languages. However, as far as these languages are concerned, the nature and scope of the measures to be taken to give effect to this Charter shall be determined in a flexible manner, bearing in mind the needs and wishes, and respecting the traditions and characteristics, of the groups which use the languages concerned."

*Example*: "Romani Ćhib is protected as a non-territorial language." (`SWE_8th_ER_MIN-LANG(2022)16E_s2_p80`)

## The corpus

### HUDOC-ECRML
The [official database](https://hudoc.ecrml.coe.int) of the Council of Europe for the reports and recommendations on the Charter. My corpus is downloaded from its API.

*Example*: the 8th evaluation report on Sweden, section 3: https://hudoc.ecrml.coe.int/eng?i=SWE_8th_ER_MIN-LANG%282022%2916E-3

### Document
The unit of the corpus: one line of `data/ecrml_corpus.jsonl`. A document is either a [paragraph](#paragraph) (34,155) or a [verdict](#verdict) (16,022). Its text is in the field `text`.

*Example*: `SWE_8th_ER_MIN-LANG(2022)16E_s3_v69` (a verdict) and `SWE-2nd-ER-CM-2006-131E_s2_p163` (a paragraph).

### `doc_id`
The unique identifier of a [document](#document): id of the report in the database + section number + `p` (paragraph) or `v` (verdict) + position in the section, numbered from 0.

*Example*: `SWE_8th_ER_MIN-LANG(2022)16E_s3_v69` = 8th evaluation report on Sweden (reference MIN-LANG(2022)16), section 3, verdict no. 69.

### Heading article
For a [paragraph](#paragraph) document, the [article](#article) of the last heading above it in the report ("Article 10 – Administrative authorities", "Paragraph 2"), saved in the field `article` and in the column `heading_article` of the Week 2 results. It is the article the paragraph is filed under, which is not always its [domain](#domain).

*Example*: `10.2` for a paragraph placed under "Article 10" and "Paragraph 2".

## Natural language processing

### Token
The unit a model reads. A tokenizer cuts a text into tokens, which can be whole words, pieces of words ([subwords](#subword)) or punctuation marks, and turns each token into a number (id). In the statistics of the dataset card, a token is simply a word separated by spaces.

*Example*: "Make available pre-school education in Meänkieli." gives 11 tokens with `distilbert-base-uncased`: `make`, `available`, `pre`, `-`, `school`, `education`, `in`, `mean`, `##kie`, `##li`, `.`

### Subword
A piece of a word, used by tokenizers such as WordPiece to represent rare words with a limited vocabulary. In WordPiece, `##` marks a piece that continues the previous one.

*Example*: "Meänkieli" → `mean` `##kie` `##li`; "Foral" → `for` `##al`.

### Zero-shot classification
Classifying texts into labels that the model has never been trained on, without any labelled example (Yin et al., 2019). The labels are given only at the moment of the classification. The usual method turns each label into a sentence and asks a [natural language inference](#natural-language-inference-nli) model whether the text implies it.

*Example*: in `enrich_corpus.py`, each text is compared with the seven sentences "This text is about education.", "This text is about media."..., and the most likely one gives its [domain](#domain).

### Few-shot prompting
Giving a language model a few solved examples (a text and its right answer) inside the prompt, before the text to classify. The model is not trained again: it only sees the examples at the moment of the answer. Without examples, the prompt is called *zero-shot*.

*Example*: `PROMPT_V2` in `prompts.py` adds three examples to `PROMPT_V1`, such as the verdict "allow documents and evidence to be produced in Basque in proceedings concerning administrative matters" with the answer `{"domain": "9"}` (judicial authorities).

### Natural language inference (NLI)
The task of deciding whether a sentence (the hypothesis) follows from another (the premise): *entailment*, *neutral* or *contradiction*. Here "inference" is the name of this task, not the general meaning of running a trained model. MNLI is a large NLI dataset in English (Williams et al., 2018).

*Example*: premise "make available pre-school education in Meänkieli"; hypothesis "This text is about education." → entailment.

### Gold standard
A set of texts with the correct answers, checked by hand, used to measure the accuracy of a model. Also called the reference.

*Example*: `results/paragraph_domains.csv`, where I gave the right [domain](#domain) to 30 paragraphs; for the 140 verdicts, the gold standard is their article.
