# ECRML Implementation Explorer
> Morgane Bona-Pellissier (master 2 pluriTAL)

A tool to search and visualise, across countries and over time, how the [European Charter for Regional or Minority Languages](https://www.coe.int/en/web/european-charter-regional-or-minority-languages) (ECRML) is implemented, based on the [evaluation reports](GLOSSARY.md#evaluation-report) of the [Council of Europe](https://www.coe.int/en/web/portal).

Every few years, a [Committee of Experts](GLOSSARY.md#committee-of-experts) evaluates each State that has ratified the Charter and gives a [verdict](GLOSSARY.md#verdict) on each of its [undertakings](GLOSSARY.md#undertaking): for example, "make available pre-school education in Meänkieli" in Sweden is *fulfilled*, *partly fulfilled* or *not fulfilled*. These verdicts are spread over 148 long reports, one per State and per monitoring cycle, so it is hard to get an overall picture, or to compare States, languages and years. The goal of this project is to turn the reports into structured data and to show them in an interactive interface:
- **a map of Europe**, where each State is coloured according to the share of its undertakings that are fulfilled, from light blue (few undertakings fulfilled) to dark blue (most undertakings fulfilled), with grey for the States without data. A single colour that gets darker (a sequential scale, as in ColorBrewer: Harrower & Brewer, 2003) can be read by colour-blind people, and the grey stays free for missing data;
- **a timeline**, to follow the changes from one monitoring cycle to the next (for example, *is Meänkieli better protected in Sweden in 2022 than in 2020?*);
- **filters** by language and by [domain](GLOSSARY.md#domain) (education, courts, media...), to answer questions such as "in which States is pre-school education in a minority language best provided?";
- **two levels, State and territory**, with a switch between them: in Spain, the Charter is applied per autonomous community, so "Catalan in Catalonia" and "Catalan in Aragon" can have very different results;
- **the explanation of each verdict**: a click on a verdict shows the paragraphs of the report in which the Committee of Experts justifies it, found with retrieval-augmented generation (Lewis et al., 2020b).

The verdicts of [Part II and Part III](GLOSSARY.md#part-ii-and-part-iii) are kept apart, because they do not measure the same commitments: a State that applies few Part III undertakings is not comparable with a State that applies many (on this "à la carte" system, see the Explanatory Report of the Charter, Council of Europe, 1992).

The legal and technical words used in this repository (undertaking, verdict, Part III, token...) are defined, with an example from the corpus for each, in the [glossary](GLOSSARY.md).

<p align="left">
  <img src="images/languages_europe.png" alt="Map of the approximate distribution of the languages spoken in Europe today" width="450">
</p>

*Approximate distribution of the languages spoken in Europe today.*  
*Map by Urion Argador (vectorization by Chabacano), from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Image-Languages-Europe.png), licensed under [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/).*

## Corpus
- Source: [HUDOC-ECRML](https://hudoc.ecrml.coe.int), the official database of the Council of Europe for the [reports and recommendations](https://www.coe.int/en/web/european-charter-regional-or-minority-languages/reports-and-recommendations) on the Charter
- Size: ~50,000 documents from 148 reports on 25 countries, 2000-2026. There are two types of [documents](GLOSSARY.md#document):
  - [`paragraph`](GLOSSARY.md#paragraph) (~34,000): one paragraph of a report (at least 30 words), with the [article](GLOSSARY.md#article) of the Charter it is filed under when the report has article headings.
  - [`verdict`](GLOSSARY.md#verdict) (~16,000): one row of a verdict table. Since 2017, the reports give the evaluation of each [undertaking](GLOSSARY.md#undertaking) in a table: one table per language, one row per undertaking, one column per verdict ([fulfilled, partly fulfilled, formally fulfilled, not fulfilled, no conclusion](GLOSSARY.md#verdict-values)), and a symbol for the [change since the previous report](GLOSSARY.md#trend). The download script reads these tables and saves each row with its fields (`language`, `article`, `undertaking`, `verdict`, `trend`) and as a sentence in `text`, so it can be searched like a paragraph. Without this, the recent reports lost most of their content (only 124 paragraphs were kept for the 5th report on Spain; now 94 paragraphs + 678 verdicts).
- Known limitation: the older reports (before 2017) give their verdicts in the text ("The [Committee of Experts](GLOSSARY.md#committee-of-experts) considers this undertaking fulfilled"), so for these reports the verdicts are only in the paragraphs, not in the verdict fields.
- Full description (fields, statistics, licence, limitations): see the [dataset card](DATASET_CARD.md).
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
python -m venv venv
source venv/bin/activate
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

Week 2 scripts (pretrained models from Hugging Face; the first run of each script downloads its model):

```bash
python tokenizer_check.py    # how the distilbert-base-uncased tokenizer cuts sentences of the corpus
python pipeline_check.py     # sentiment analysis on a few sentences of the corpus
python enrich_corpus.py      # zero-shot classification of the domain of a sample -> results/domain_sample.csv
python plot_corpus.py        # figure of the dataset card -> images/documents_per_state.svg
```

Week 2 extensions: `ner_check.py` (named entities), `label_test.py` (three wordings of the zero-shot labels), `tokenizer_compare.py` (uncased vs cased tokenizer), `llm_domain_check.py` (the local LLM on the same task as `enrich_corpus.py`).

Week 3 scripts (local LLM; needs Ollama and `ollama pull qwen2.5:3b`):

```bash
python generation_check.py              # the same prompt with different temperatures and seeds
python llm_enrich.py                    # llm_classify() on four test texts
python llm_enrich.py "your text"        # llm_classify() on your own text
python llm_enrich.py --compare          # LLM vs Week 2 pipeline on the sample -> results/llm_vs_pipeline.csv
python llm_enrich.py --compare --prompt v2   # the same with the few-shot prompt -> results/llm_vs_pipeline_v2.csv
python plot_llm_vs_pipeline.py         # figure of the comparison -> images/llm_vs_pipeline.svg
python llm_enrich.py --compare --prompt v3   # extension (a): one constraint reworded -> results/llm_vs_pipeline_v3.csv
python enrich_corpus.py --test          # test sample on Finland and the United Kingdom -> results/domain_test.csv
python llm_enrich.py --compare --test --prompt v2   # a prompt on the test sample -> results/llm_vs_pipeline_test_v2.csv
python time_check.py                    # extension (c): speed of the two systems on 10 documents
python llm_enrich.py --schema           # extension (d): JSON schema instead of format="json"
```

## How the LLM enrichment works
`llm_classify(text)` in `llm_enrich.py` asks the local model `qwen2.5:3b` (Ollama) which [domain](GLOSSARY.md#domain) of the Charter a text is about: one of Articles 8 to 14, or `none`. It uses the prompt `PROMPT_V1` of `prompts.py` (the current version; the few-shot `PROMPT_V2` is not significantly better, see `notes/week_3.md`), temperature 0, and `format="json"`. The answer is validated as a JSON object `{"domain": "<key>"}`; if it is invalid, the model is asked again (2 retries), and the function returns `"unknown"` instead of crashing. On the Week 2 sample (170 texts), it agrees with the zero-shot pipeline for 78% of the texts, and finds the right domain for 79% of the verdicts and 43% of the paragraphs (pipeline: 78% and 60%).

## Week 1 Progress
I set up the project repository, a corpus loader, a TF-IDF search baseline and a local LLM with Ollama. My corpus is made of about 50,000 documents (34,000 paragraphs and 16,000 rows of verdict tables) from 148 evaluation reports of the European Charter for Regional or Minority Languages, covering 25 countries from 2000 to 2026. I chose paragraphs and table rows as documents so that search results point to a precise passage or verdict of a report.  
One issue I encountered: since 2017, the reports give their verdicts in *tables*, and my first download script skipped the table cells because they were shorter than 30 words, so the recent reports lost most of their content (only 124 paragraphs were kept for the 5th report on Spain). I solved it by reading each row of these tables separately: the script saves the language, the undertaking and the verdict in separate fields, and also writes them as a sentence that can be searched like a paragraph.

## Week 2 Progress
I explored pretrained models from Hugging Face on my corpus: how a [subword](GLOSSARY.md#subword) tokenizer cuts the names of minority languages ("Meänkieli" becomes `mean ##kie ##li`, so the model receives the same first token as the unrelated English word "mean"), a sentiment pipeline, and a [zero-shot](GLOSSARY.md#zero-shot-classification) classifier (`valhalla/distilbart-mnli-12-9`) that gives each text the [domain](GLOSSARY.md#domain) of the Charter it is about (education, courts, administration, media, culture, economic and social life, transfrontier exchanges). It finds the right domain for 78% of a sample of 140 verdicts and 60% of 30 paragraphs that I annotated by hand; the results are in `results/`. I also wrote a dataset card (`DATASET_CARD.md`) and compared the classifier with my local LLM, which gets similar results. Finally, I measured the speed of the classifier: it would take about 18 hours to classify the whole corpus on my CPU, but only about 35 minutes on the GPU of my lab server.  
One issue I encountered: to build the reference of the zero-shot task, I had to give a domain to each paragraph by hand, and some paragraphs are unclear when they are read alone (for example "The Committee of Experts is not in a position to conclude on the fulfilment of this undertaking"). In the original reports, the answer is in the heading above the paragraph ("Article 13 - Economic and social life", "Paragraph 2"), but my corpus did not keep these headings, because they are shorter than 30 words. So for each unclear paragraph, I had to find it again in the original report. I changed the download script so that it remembers the last heading and gives its article to the paragraphs below it: 69% of the paragraphs now have an article.

## Week 3 Progress
I rebuilt the Week 2 task with my local LLM: `llm_classify()` in `llm_enrich.py` asks `qwen2.5:3b` (temperature 0, chosen after testing temperatures and seeds in `generation_check.py`) for the domain of a text, validates the JSON answer, retries if needed, and never crashes. On the same 170 texts as the Week 2 pipeline, the two systems agree on 78% of the texts; the LLM is as good on the verdicts (79% against 78%) but worse on the paragraphs (43% against 60%), and they share about half of their mistakes, often the same wrong answer "administration"; among the others, the LLM understands the transfrontier undertakings that the pipeline missed, but it is even more misled by the word "administrative". A few-shot version of the prompt (`PROMPT_V2`) did not change the agreement. To avoid testing it on the texts I used to write it, I took its examples outside the sample and made a second sample on Finland and the United Kingdom: there, it finds 5 more verdicts out of 135, because it fixes the education mistakes, but it makes the judicial ones worse.  
One issue I encountered: in my first prompt, the text to classify came at the end, after the instructions, and the model classified an undertaking on pre-school education as "transfrontier exchanges". I solved it by putting the text right after the context and before the question: the same model then answered "education".

## References
References cited in this repository (README, dataset card, glossary and notes):

- Artstein, R., & Poesio, M. (2008). Inter-coder agreement for computational linguistics. *Computational Linguistics*, 34(4), 555–596.
- Chalkidis, I., Fergadiotis, M., Malakasiotis, P., Aletras, N., & Androutsopoulos, I. (2020). LEGAL-BERT: The Muppets straight out of Law School. In *Findings of EMNLP 2020*.
- Council of Europe (1992). *Explanatory Report to the European Charter for Regional or Minority Languages* (ETS No. 148). Strasbourg.
- Gilardi, F., Alizadeh, M., & Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. *Proceedings of the National Academy of Sciences*, 120(30).
- Harrower, M., & Brewer, C. A. (2003). ColorBrewer.org: An online tool for selecting colour schemes for maps. *The Cartographic Journal*, 40(1), 27–37.
- Lewis, M., Liu, Y., Goyal, N., Ghazvininejad, M., Mohamed, A., Levy, O., Stoyanov, V., & Zettlemoyer, L. (2020a). BART: Denoising sequence-to-sequence pre-training for natural language generation, translation, and comprehension. In *Proceedings of ACL 2020*.
- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020b). Retrieval-augmented generation for knowledge-intensive NLP tasks. In *Advances in Neural Information Processing Systems 33 (NeurIPS 2020)*.
- Merry, S. E. (2016). *The Seductions of Quantification: Measuring Human Rights, Gender Violence, and Sex Trafficking*. University of Chicago Press.
- Nogueira López, A., Ruiz Vieytez, E. J., & Urrutia Libarona, I. (Eds.) (2012). *Shaping Language Rights: Commentary on the European Charter for Regional or Minority Languages in Light of the Committee of Experts' Evaluation*. Council of Europe Publishing.
- Sclar, M., Choi, Y., Tsvetkov, Y., & Suhr, A. (2024). Quantifying language models' sensitivity to spurious features in prompt design. In *Proceedings of ICLR 2024*.
- Williams, A., Nangia, N., & Bowman, S. R. (2018). A broad-coverage challenge corpus for sentence understanding through inference. In *Proceedings of NAACL-HLT 2018*.
- Woehrling, J.-M. (2005). *The European Charter for Regional or Minority Languages: A Critical Commentary*. Council of Europe Publishing.
- Yin, W., Hay, J., & Roth, D. (2019). Benchmarking zero-shot text classification: Datasets, evaluation and entailment approach. In *Proceedings of EMNLP-IJCNLP 2019*.
- Zhao, T. Z., Wallace, E., Feng, S., Klein, D., & Singh, S. (2021). Calibrate before use: Improving few-shot performance of language models. In *Proceedings of ICML 2021*.
- Ziems, C., Held, W., Shaikh, O., Chen, J., Zhang, Z., & Yang, D. (2024). Can large language models transform computational social science? *Computational Linguistics*, 50(1), 237–291.

Further reading:

- Aletras, N., Tsarapatsanis, D., Preoţiuc-Pietro, D., & Lampos, V. (2016). Predicting judicial decisions of the European Court of Human Rights: A natural language processing perspective. *PeerJ Computer Science*, 2, e93.
- Chalkidis, I., Jana, A., Hartung, D., Bommarito, M., Androutsopoulos, I., Katz, D. M., & Aletras, N. (2022). LexGLUE: A benchmark dataset for legal language understanding in English. In *Proceedings of ACL 2022*.
- de Varennes, F. (1996). *Language, Minorities and Human Rights*. Martinus Nijhoff Publishers.
- Hagan, M. *Law by Design*. Legal Design Lab, Stanford (online book).
- Huss, L. (1999). *Reversing Language Shift in the Far North: Linguistic Revitalization in Northern Scandinavia and Finland*. Acta Universitatis Upsaliensis.
- Landman, T. (2006). *Studying Human Rights*. Routledge.
- Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2024). Lost in the middle: How language models use long contexts. *Transactions of the ACL*, 12, 157–173.
- Pietikäinen, S., Huss, L., Laihiala-Kankainen, S., Aikio-Puoskari, U., & Lane, P. (2010). Regulating multilingualism in the North Calotte: The case of Kven, Meänkieli and Sámi languages. *Acta Borealia*, 27(1), 1–23.
- Rust, P., Pfeiffer, J., Vulić, I., Ruder, S., & Gurevych, I. (2021). How good is your tokenizer? On the monolingual performance of multilingual language models. In *Proceedings of ACL-IJCNLP 2021*.
- Sanh, V., Debut, L., Chaumond, J., & Wolf, T. (2019). DistilBERT, a distilled version of BERT: Smaller, faster, cheaper and lighter. *NeurIPS 2019 Workshop on Energy Efficient Machine Learning and Cognitive Computing*.
- Strubell, M., & Boix-Fuster, E. (Eds.) (2011). *Democratic Policies for Language Revitalisation: The Case of Catalan*. Palgrave Macmillan.

