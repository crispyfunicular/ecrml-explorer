# Dataset Card: ECRML Evaluation Reports Corpus

## Description
This corpus contains the [evaluation reports](GLOSSARY.md#evaluation-report) of the [European Charter for Regional or Minority Languages](https://www.coe.int/en/web/european-charter-regional-or-minority-languages) (ECRML), a [Council of Europe treaty](https://www.coe.int/en/web/conventions/full-list?module=treaty-detail&treatynum=148) (CETS No. 148), in which a [Committee of Experts](GLOSSARY.md#committee-of-experts) checks at regular intervals whether each State meets the [undertakings](GLOSSARY.md#undertaking) it chose in the [text of the Charter](https://rm.coe.int/1680695175) (for example, to offer pre-school education in Sami). The reports come from **HUDOC-ECRML, the official database of the Council of Europe**, and contain the Committee's analysis and its [verdict](GLOSSARY.md#verdict) on each undertaking. They cover 25 States **from 2000 to 2026**, in the domain of **language rights and international law**.

## Source & Licensing
- Source: [HUDOC-ECRML](https://hudoc.ecrml.coe.int), the official database of the Council of Europe for the [reports and recommendations](https://www.coe.int/en/web/european-charter-regional-or-minority-languages/reports-and-recommendations) on the Charter. Only the **evaluation reports of the Committee of Experts** are kept, in their **English** version.
- Corpus up to date as of 9 December 2026 (date of the last download). The database grows with each new report, so a new download gives a different corpus.
- The **code** of this repository is under the [MIT licence](https://mit-license.org/) (see [LICENSE](LICENSE)).
- The **texts** are reports of the Council of Europe (© Council of Europe, Strasbourg) and are not covered by the MIT licence. According to the [legal notice](https://www.coe.int/en/web/portal/disclaimer) of the Council of Europe, their reproduction "is authorised for private use and for informational and educational uses relating to the Council of Europe's work", on two conditions: the source must be indicated, and no charge may be made for reproduction. Any other use, including commercial use, needs a prior written authorisation of the Council of Europe.
- The **corpus file** is not distributed in this repository (`data/` is in `.gitignore`): you rebuild it yourself with the download script.
- *Why this use is allowed*: this corpus is used for an educational project about the implementation of the Charter, which is part of the Council of Europe's work. Each document gives its source (`report_title` and `source_url`), and nothing is charged. If you use the corpus, cite the original reports in the same way.

| Requirement of the Council of Europe | How this project meets it |
|---|---|
| Private, informational or educational use relating to the Council of Europe's work | Educational project on the implementation of the Charter |
| The source must be indicated | `report_title` and `source_url` in every document |
| No charge for reproduction | Free; the corpus file is not distributed |
| Prior written authorisation for any other use (e.g. commercial) | No commercial use |

## Structure
One JSON object per line in `data/ecrml_corpus.jsonl`. All values are strings.  

| Field | Meaning | Example |
|---|---|---|
| [`doc_id`](GLOSSARY.md#doc_id) | Unique id: report id + section number + `p` (paragraph) or `v` (verdict) + position | `SWE_8th_ER_MIN-LANG(2022)16E_s3_v69` |
| `type` | [`paragraph`](GLOSSARY.md#paragraph) or [`verdict`](GLOSSARY.md#verdict) | `verdict` |
| `country` | ISO 3166-1 alpha-3 code of the State | `SWE` |
| `cycle` | [Monitoring cycle](GLOSSARY.md#monitoring-cycle) of this State (each State has its own numbering) | `8` |
| `year` | Year the report was adopted (empty for 77 documents: date missing in the database) | `2022` |
| `section` | Part of the report: `SUM` (executive summary), `1` to `4` (chapters) | `3` |
| `report_title` | Title of the report, as given by the database | `Eighth evaluation report on Sweden` |
| `source_url` | Link to the section in HUDOC-ECRML | `https://hudoc.ecrml.coe.int/eng?i=...` |
| `language` | *Verdicts only.* Language, sometimes with its [territory](GLOSSARY.md#territory), as written in the table | `Meänkieli`, `Basque in Navarre` |
| `article` | [Article](GLOSSARY.md#article) of the Charter. Verdicts: article, paragraph and sub-paragraph, from the table. Paragraphs: article and paragraph, from the last heading above the paragraph in the report (empty if there is none) | `8.1.aiii`, `10.2` |
| `undertaking` | *Verdicts only.* Text of the undertaking | `make available pre-school education in Meänkieli [...]` |
| `verdict` | *Verdicts only.* [Value of the verdict](GLOSSARY.md#verdict-values): `fulfilled`, `partly fulfilled`, `formally fulfilled`, `not fulfilled` or `no conclusion` | `partly fulfilled` |
| `trend` | *Verdicts only.* [Change since the previous report](GLOSSARY.md#trend): `improvement`, `deterioration`, `no change`, `first evaluation` | `no change` |
| `text` | The paragraph, or the verdict written as a sentence | `Eighth evaluation report on Sweden, Meänkieli, article 8.1.aiii (...): the Committee of Experts considers this undertaking partly fulfilled (...)` |

For paragraphs, `language`, `undertaking`, `verdict` and `trend` are empty strings.

**Each document is either one paragraph of a report or one row of a verdict table**, so a search result points to a precise passage or verdict. The field used as `documents` (the texts that are searched and processed) is **`text`**: `load_corpus.py` puts all the `text` values in the list `documents`, and the full rows in the list `ds`, in the same order.

### What a "verdict" is
A verdict is the conclusion of the Committee of Experts on one undertaking for one language: the reports write "the Committee of Experts considers this undertaking fulfilled". It is not a court decision: the Committee is a body of independent experts, its conclusions are not legally binding, and they lead to recommendations to the State. The five values (`fulfilled`, `partly fulfilled`, `formally fulfilled`, `not fulfilled`, `no conclusion`) are defined, with an example for each, in the [glossary](GLOSSARY.md#verdict-values).

## Size & Statistics
- **50,177 documents** (43.0 MB, JSONL) from **148 reports** on **25 States**, adopted between **2000 and 2026**.
  - `paragraph`: 34,155 documents.
  - `verdict`: 16,022 documents.
- **3,351,433 tokens**, **67 tokens per document** on average (output of `python load_corpus.py`; a [token](GLOSSARY.md#token) is a word separated by spaces). Paragraphs: 77 tokens on average (median 62, from 30 to 1,516). Verdicts: 45 tokens on average (median 42, from 26 to 92), because each verdict is written as one long sentence that repeats the report title, the language and the undertaking.
- Verdicts: 7,345 fulfilled, 3,529 not fulfilled, 3,135 partly fulfilled, 1,183 no conclusion, 830 formally fulfilled.
- Documents per State:

![Number of documents per State, split into paragraphs and verdicts](images/documents_per_state.svg)


| State | Reports | Years | Paragraphs | Verdicts |
|---|--:|---|--:|--:|
| ARM Armenia | 6 | 2005–2025 | 1,336 | 568 |
| AUT Austria | 5 | 2004–2023 | 1,215 | 362 |
| BIH Bosnia and Herzegovina | 4 | 2013–2026 | 676 | 1,320 |
| CHE Switzerland | 8 | 2001–2022 | 1,020 | 420 |
| CYP Cyprus | 7 | 2006–2024 | 614 | 71 |
| CZE Czech Republic | 5 | 2009–2024 | 980 | 278 |
| DEU Germany | 7 | 2002–2022 | 3,116 | 1,155 |
| DNK Denmark | 6 | 2003–2023 | 509 | 99 |
| ESP Spain | 6 | 2005–2024 | 3,944 | 1,381 |
| FIN Finland | 5 | 2001–2018 | 1,090 | 351 |
| GBR United Kingdom | 6 | 2003–2024 | 1,545 | 459 |
| HRV Croatia | 7 | 2000–2024 | 1,411 | 810 |
| HUN Hungary | 8 | 2001–2025 | 2,115 | 1,066 |
| LIE Liechtenstein | 7 | 2001–2017 | 39 | 0 |
| LUX Luxembourg | 5 | 2008–2019 | 28 | 0 |
| MNE Montenegro | 6 | 2009–2023 | 819 | 343 |
| NLD Netherlands | 6 | 2001–2019 | 829 | 108 |
| NOR Norway | 9 | 2001–2026 | 1,280 | 554 |
| POL Poland | 4 | 2011–2023 | 1,501 | 1,372 |
| ROU Romania | 3 | 2011–2023 | 1,224 | 1,503 |
| SRB Serbia | 5 | 2008–2023 | 1,108 | 1,134 |
| SVK Slovakia | 6 | 2005–2025 | 2,695 | 1,158 |
| SVN Slovenia | 6 | 2003–2025 | 1,070 | 376 |
| SWE Sweden | 8 | 2002–2022 | 2,213 | 384 |
| UKR Ukraine | 3 | 2008–2017 | 1,778 | 750 |

Some States are missing because they have not ratified the Charter (for example Ireland or France), or because no English evaluation report is in the database.

## Collection & Processing
The corpus is built by [download_corpus.py](download_corpus.py) (about 20 minutes):
1. It asks the HUDOC-ECRML search API for the list of all report sections and their metadata.
2. It keeps the English evaluation reports, and in them the executive summary and chapters 1 to 4. It skips the comments of the national authorities (`COM` sections), because they are not written by the Committee of Experts.
3. It downloads each section as HTML.
4. **Verdict tables** (in the reports adopted since 2017): one table per language, one row per undertaking. The script reads each row: the verdict is the column that contains a symbol, and the symbol gives the trend. Each row becomes one `verdict` document.
5. **Paragraphs**: every `<p>` or `<li>` block of at least 30 words. Footnotes and shorter lines are skipped. The headings "Article 10 – ..." and "Paragraph 2" are not kept as documents, but the paragraphs below them get their article (`10.2`). A numbered heading ("2.3.2. The Finnish language") resets the article.
6. A text that appears more than once in the corpus (for example a quotation of the Charter) is kept only once.

No text is changed apart from whitespace normalisation. Nothing is annotated by hand. The script waits 0.5 seconds between two requests to limit the load on the server.

## Limitations & Biases
### Who and what is over- or under-represented
- **Some States weigh much more than others**: Spain, Germany and Slovakia together have 27% of the documents, Liechtenstein and Luxembourg less than 0.2% (see the figure above). States with many languages under [Part III](GLOSSARY.md#part-ii-and-part-iii) (more undertakings, longer reports) are over-represented.
- **Verdicts before 2017 are missing from the verdict fields.** Older reports give their conclusions in the text ("the Committee of Experts considers this undertaking fulfilled"), so these verdicts are only in the paragraphs. LIE and LUX have no verdict documents at all.
- **Recent reports have more verdicts and fewer paragraphs**: since 2017 most of the content is in the tables, so 84% of the paragraphs come from reports adopted before 2017.
- **One point of view**: the corpus only contains the Committee of Experts' evaluation, not the comments of the States, not the State [periodical reports](GLOSSARY.md#periodical-report), and not the [recommendations](GLOSSARY.md#recommendation) of the [Committee of Ministers](GLOSSARY.md#committee-of-ministers).
- **English only**: reports that exist only in another language are not included.

### What is noisy
- **Text quality**: some older reports come from OCR and contain errors ("ail of" instead of "all of"). A few titles are raw file names ("SpainECRML6_en").
- **The article of a paragraph is the article it is filed under, not always its topic.** 69% of the paragraphs have one (from 43% to 82% depending on the State; none for LIE and LUX). The recent reports have no article headings, so their paragraphs often have none. For languages covered only by Part II, every topic (including education) is filed under Article 7. In a few cases the heading is wrong: a quotation of a national law formatted as a heading ("Article 25" in the first report on the Czech Republic), or a summary table read as one paragraph in the recent reports.
- **The `language` field mixes language and territory.** In some States (Spain, Germany, Switzerland) the Charter is applied and evaluated per territory, for example "Catalan in Catalonia" and "Catalan in Aragon". The labels also change between reports: "Basque in Navarre" (2019) becomes "Basque in the Foral Community of Navarre" (2024). Grouping by language therefore needs a mapping table, which is not provided yet.
- **Paragraphs have no language field**, even when they discuss one language.
- **Short passages are lost**: lines under 30 words are skipped, including some short but meaningful sentences.
- **The table parser depends on the table layout** (column headers, "concerning [language]" in the header). A change of layout in future reports could break it without an error message.

### What this corpus should not be used for
- **Not an official dataset of the Council of Europe, and not a legal source.** The Council of Europe states that a document available online is not an official publication, so it cannot be guaranteed to reproduce the officially adopted text faithfully. Always check the original report (`source_url`) before quoting it.
- **Not to rank States with raw percentages.** Verdicts covered by Part II and Part III of the Charter are not marked. Some languages are evaluated only under Article 7 (about 12 rows per table), and others under many Part III articles (up to 80 rows). Raw percentages of "fulfilled" verdicts can be misleading. On the risks of turning nuanced legal assessments into numbers, see Merry (2016).
- **Not to compare States by cycle.** The 5th cycle of Spain (2019) and the 5th cycle of Austria (2023) are not the same period. Use `year` to compare over time.
- **Not for commercial use** without the authorisation of the Council of Europe (see *Source & Licensing*).
- **Not with general-purpose models whose output is taken as true without checking.** The vocabulary of the reports is legal and specific, and the names of minority languages are rare in general English. In the Week 2 tests, the tokenizer of `distilbert-base-uncased` cut "Meänkieli" into `mean ##kie ##li`, and a [zero-shot](GLOSSARY.md#zero-shot-classification) model (`valhalla/distilbart-mnli-12-9`, trained on everyday English) found the domain of only 78% of the verdicts and 60% of the paragraphs (see `results/domain_sample.csv`): it classified 11 of 20 transfrontier undertakings as culture, and 5 of 20 judicial undertakings as administration. The result also depends on the words of the labels: with a smaller version of the same model (`distilbart-mnli-12-1`), the accuracy on the verdicts fell from 72% to 66% with other wordings of the same domains (see `results/label_wordings.csv`). Model labels on this corpus need a [reference set](GLOSSARY.md#gold-standard) checked by hand.

Intended users: linguists, legal researchers and minority-language organisations who want to search the reports and follow the implementation of the Charter across countries and over time.
