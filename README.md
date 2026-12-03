# ECRML Implementation Explorer
> Morgane Bona-Pellissier (master 2 pluriTAL)

A tool to search and visualise, across countries and over time, how the European Charter for Regional or Minority Languages (ECRML) is implemented, based on the evaluation reports of the Council of Europe.

## Corpus
- Source: [HUDOC-ECRML](https://hudoc.ecrml.coe.int), the official database of the Council of Europe for the [reports and recommendations](https://www.coe.int/en/web/european-charter-regional-or-minority-languages/reports-and-recommendations) on the Charter
- Size: ~50,000 documents from 148 reports on 25 countries, 2000-2026. There are two types of documents:
  - `paragraph` (~34,000): one paragraph of a report (at least 30 words).
  - `verdict` (~16,000): one row of a verdict table. Since the 5th monitoring cycle (2019), the reports give the evaluation of each undertaking in a table: one table per language, one row per undertaking, one column per verdict (fulfilled, partly fulfilled, formally fulfilled, not fulfilled, no conclusion), and a symbol for the change since the previous report. The download script reads these tables and saves each row with its fields (`language`, `article`, `undertaking`, `verdict`, `trend`) and as a sentence in `text`, so it can be searched like a paragraph. Without this, the recent reports lost most of their content (only 124 paragraphs were kept for the 5th report on Spain; now 94 paragraphs + 678 verdicts).
- Known limitation: the older reports (before 2019) give their verdicts in the text ("The Committee of Experts considers this undertaking fulfilled"), so for these reports the verdicts are only in the paragraphs, not in the verdict fields.
- Why I chose it: I have a strong interest in both minority languages and Europe. As I hold a Master's degree in International, European and Comparative Law, I wanted to use these skills to develop a visualisation tool that could help my fellow linguists who work for better protection of minority languages all over Europe.

### Example of a verdict table
Four rows of the table on Meänkieli in the [8th evaluation report on Sweden](https://hudoc.ecrml.coe.int/eng?i=SWE_8th_ER_MIN-LANG%282022%2916E-3) (2022), with the undertakings shortened. The symbol shows the change since the previous report: ↗ improvement, ↙ deterioration, = no change (and x for a first evaluation).

| Article | Undertakings of Sweden concerning Meänkieli | fulfilled | partly fulfilled | formally fulfilled | not fulfilled | no conclusion |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 7.1.a | recognition of Meänkieli as an expression of cultural wealth | = | | | | |
| 7.1.c | resolute action to promote Meänkieli | | ↗ | | | |
| 8.1.aiii | make available pre-school education in Meänkieli [...] | | = | | | |
| 8.1.biv | make available primary education in Meänkieli [...] | | | | ↙ | |

The download script turns each row into a Python dictionary (one document), and writes it as one line of the file `data/ecrml_corpus.jsonl` (JSONL format: one JSON object per line). `load_corpus.py` reads these lines back as dictionaries in the list `ds`. For example, the row 8.1.aiii becomes (`section` and `source_url` omitted, `undertaking` and `text` shortened here):

```json
{
  "doc_id": "SWE_8th_ER_MIN-LANG(2022)16E_s3_v69",
  "type": "verdict",
  "country": "SWE",
  "cycle": "8",
  "year": "2022",
  "report_title": "Eighth evaluation report on Sweden",
  "language": "Meänkieli",
  "article": "8.1.aiii",
  "undertaking": "make available pre-school education in Meänkieli [...]",
  "verdict": "partly fulfilled",
  "trend": "no change",
  "text": "Eighth evaluation report on Sweden, Meänkieli, article 8.1.aiii (make available pre-school education in Meänkieli [...]): the Committee of Experts considers this undertaking partly fulfilled (change since the previous report: no change)."
}
```

## Setup
Install:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Download the corpus (about 20 minutes, creates `data/ecrml_corpus.jsonl`):

```bash
python download_corpus.py
```

Print the corpus statistics (by default all countries; to keep only some, fill the `COUNTRIES` list at the top of `load_corpus.py`):

```bash
python load_corpus.py
```

Search the corpus with the TF-IDF baseline:

```bash
python baseline_search.py "teaching of Sami in primary schools"
python baseline_search.py "teaching of Sami in primary schools" --top-k 10   # show 10 results (default: 5)
```

Ask a question to the local LLM (needs [Ollama](https://ollama.com) and `ollama pull qwen2.5:1.5b`):

```bash
python llm_check.py                                     # default question about TF-IDF
python llm_check.py "your question" --model qwen2.5:3b  # your own question, another model
```

## Week 1 Progress
I set up the project repository, a corpus loader, a TF-IDF search baseline and a local LLM with Ollama. My corpus is made of about 50,000 documents (34,000 paragraphs and 16,000 rows of verdict tables) from 148 evaluation reports of the European Charter for Regional or Minority Languages, covering 25 countries from 2000 to 2026. I chose paragraphs and table rows as documents so that search results point to a precise passage or verdict of a report.  
One issue I encountered: since 2019, the reports give their verdicts in *tables*, and my first download script skipped the table cells because they were shorter than 30 words, so the recent reports lost most of their content (only 124 paragraphs were kept for the 5th report on Spain). I solved it by reading each row of these tables separately: the script saves the language, the undertaking and the verdict in separate fields, and also writes them as a sentence that can be searched like a paragraph.
