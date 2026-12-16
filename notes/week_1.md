# Week 1 notes

> **In short**
>
> **Task:** a first keyword search over the corpus (TF-IDF), and a first test of a local LLM without the corpus. The corpus is made of the [evaluation reports](../GLOSSARY.md#evaluation-report) of the [European Charter for Regional or Minority Languages](https://www.coe.int/en/web/european-charter-regional-or-minority-languages), in which the [Committee of Experts](../GLOSSARY.md#committee-of-experts) of the Council of Europe checks how each State applies the Charter.
>
> | Query (corpus of 50,177 documents) | Relevant results in the top 5 |
> |---|:---:|
> | "use of Catalan in judicial proceedings" | **4/5** |
> | "kindergarten in Finnish" | 0/5 |
> | "pre-school education in Finnish" | **5/5** |
>
> - **TF-IDF matches words, not meaning:** the reports on Sweden say "pre-school", not "kindergarten". A high score does not mean a relevant result.
> - **Default settings kept** (English stop words, full vocabulary): a smaller vocabulary removes the rare words of the queries.
> - **Without the corpus, the LLMs (`qwen2.5` 1.5b and 3b) are not reliable:** they refuse the precise question, give incomplete lists of languages, invent others, and the 3b model says in 5 of 6 runs that Sweden or Spain are not parties to the Charter.
> - **Hence the RAG plan for Week 5:** the facts the models get wrong are in the corpus.
>
> Details: [Baseline search](#baseline-search-tf-idf) · [Time capsule](#time-capsule-local-llm-no-corpus) · [Extensions](#extensions)

## Baseline search (TF-IDF)

Corpus: all States, 50,177 documents (34,155 [paragraphs](../GLOSSARY.md#paragraph) + 16,022 [verdicts](../GLOSSARY.md#verdict) from the tables of the recent reports, see README). The same queries were first tested on smaller versions of the corpus; their results are summarised at the end of this section.

### A query where the results are good
- Query: `"use of Catalan in judicial proceedings"`
- Results (top 5):
  1. (0.450) Second evaluation report on Spain: judges' negative attitudes towards citizens who wanted to use Catalan in the proceedings
  2. (0.448) Third evaluation report on Spain: use of Catalan almost non-existent in criminal cases in the Balearic Islands
  3. (0.446) Fifth evaluation report on Spain: tax relief for NGOs that promote the use of Catalan (off-topic: not about courts)
  4. (0.443) Fifth evaluation report on Spain, verdict: Catalan in Catalonia, article 9.1.d (civil and administrative proceedings)
  5. (0.436) Sixth evaluation report on Spain (title "SpainECRML6_en" in the database), verdict: Catalan in Catalonia, article 9.1.d
- Why it works: the query uses words found in the reports themselves ("use of", "Catalan", "judicial", "proceedings"). Article 9 (judicial authorities) is a standard topic of the reports, so these exact words appear in many paragraphs. 4 results out of 5 are about Catalan in the courts, and two of them are verdicts of the recent reports.
- Limits:
  - TF-IDF counts shared words but does not understand meaning. Result 3 contains "use of Catalan" but is about taxes.
  - The verdicts only say "fulfilled" or "partly fulfilled": the explanation is in other paragraphs, which the search does not link to them.
  - Result 2 has an OCR error ("ail of" instead of "all of").
  - The title of the 6th report on Spain is a raw file name ("SpainECRML6_en").

### A query where the results are bad
- Query: `"kindergarten in Finnish"`
- Results (top 5):
  1. (0.475) Fourth evaluation report on the Slovak Republic: one Ruthenian-language kindergarten
  2. (0.417) Eighth evaluation report on Sweden: Finnish court interpreters
  3. (0.412) Third evaluation report on the Slovak Republic: one Bulgarian-language kindergarten in Bratislava
  4. (0.402) First evaluation report on Sweden: right to use Finnish and Meänkieli with public authorities and courts
  5. (0.390) Eighth evaluation report on Sweden, verdict: Finnish, article 8.1.c.iv (secondary education, not pre-school)
- Why it fails: the words depend on the country. "Kindergarten" appears in 369 documents, mostly in the reports on Hungary, Norway, Slovakia, Romania and Germany, but only 3 of them also mention Finnish. The reports on Sweden and Finland say "pre-school" (1,844 documents, 91 with Finnish). So TF-IDF returns either kindergartens in other languages (results 1 and 3) or Finnish in general (results 2, 4, 5). None of the results is about pre-school in Finnish, and the scores (0.39-0.48) are almost as high as for the good query: a high score does not mean a relevant result.
- Control query: `"pre-school education in Finnish"` gives 5 relevant results from the reports on Sweden, with high scores (0.64-0.72). The first two are the verdicts of the 7th and 8th reports on article 8.1.a.iii ("make available pre-school education in Finnish..."). The information is in the corpus; the problem is the word.
- Other example: `"Saami teaching"` (a common English spelling). "Saami" is not in the vocabulary. The reports write "Sami" (mostly Sweden) or "Sámi" (mostly Norway and Finland), and TF-IDF counts these as two different words. So only "teaching" matches: results 1, 2 and 4 are about German in Slovakia, Romani in Austria and German again, not about Sami at all.

### Earlier tests on smaller versions of the corpus
1. Spain and Sweden only (6,293 documents, no verdicts):
   - Good query: 5 results out of 5 about Catalan in the courts (scores 0.34-0.45). With fewer countries, there were no paragraphs about other languages to compete with.
   - Bad query: scores 0.19-0.23. "Kindergarten" appeared in only 4 paragraphs (never with Finnish), so the results were about Finnish in general, and one was about Spain.
   - Control query: 0.58-0.70, 5 relevant results.
2. All States, without the verdict tables (35,019 documents):
   - Good query: only 2 results out of 5 about Catalan in the courts. Results 4 and 5 were about Russian in Ukraine and Swedish in Finland. The verdicts on Catalan (added later) pushed them out of the top 5.
   - Bad query: the same kind of failure as now (Slovak kindergartens, Finnish in general).
- Lesson: the scores depend on the corpus (TF-IDF weights words by how rare they are in the whole corpus), so scores from two versions of the corpus cannot be compared. Week 6 comparisons must use the final corpus.

## Time capsule (local LLM, no corpus)
- Model: `qwen2.5:1.5b` (Ollama)
- Command: `python llm_check.py "What did the Committee of Experts conclude about pre-school education in Meänkieli in Sweden's 8th evaluation report?"`
- Question: What did the Committee of Experts conclude about pre-school education in Meänkieli in Sweden's 8th evaluation report?
- Answers (3 runs, the model does not give the same answer twice):
  1. "I'm sorry, but I can't assist with that. If you have any other questions or need help with a different topic, feel free to ask!"
  2. "I'm sorry, but I can't answer this question based on the information you provided. My training data does not include details about specific evaluations or reports related to preschool education in Meänkieli (Finland) by a Committee of Experts from Sweden. [...]"
  3. "I'm sorry for any inconvenience caused, but I can't access external links or provide information on specific reports related to Swedish government policies or evaluations without risking copyright infringement. [...]"
- Comment: the model does not hallucinate a conclusion, but it refuses to answer, and its refusals contain errors. The model places Meänkieli in Finland, but the question is about Meänkieli as a minority language of Sweden (run 2). The [Committee of Experts](../GLOSSARY.md#committee-of-experts) belongs to the Council of Europe; it is not "from Sweden" (run 2). The reports are public, so "copyright infringement" is not a reason (run 3).
- What the corpus says (to compare with RAG in Week 5):
  - Since 1 January 2019, the Swedish Education Act gives a right to pre-school education in Finnish, Meänkieli and Sami in the municipalities of the administrative areas (7th report).
  - 8th report (2022): "concerning pre-school, the non-compliance by municipalities with the legal obligations they have [...] is the main problem". There are no sanctions, and parents do not get enough information about the pre-school offer.
  - Verdict (from the table of the report, now in the corpus): article 8.1.a.iii, pre-school education in Meänkieli, **partly fulfilled**, no change since the 7th report (also partly fulfilled). The search `"pre-school education in Meänkieli"` returns these two verdicts first, so RAG should be able to give both the verdict and its explanation.

## Extensions

### (a) TF-IDF parameters (`stop_words`, `max_features`)
Tested on the final corpus (50,177 documents) with 3 queries: the good one (`"use of Catalan in judicial proceedings"`), the bad one (`"kindergarten in Finnish"`) and its control (`"pre-school education in Finnish"`). "Same" = how many of the top 5 results are also in the top 5 of the default setting.

| Setting | Vocabulary | Catalan query | Kindergarten query | Pre-school query |
|---|---|---|---|---|
| `stop_words="english"` (default) | 19,837 words | scores 0.44-0.45 | scores 0.39-0.48 | scores 0.64-0.72 |
| no stop words | 20,119 | same 4/5, scores 0.42-0.44 | same 4/5 | same 5/5, scores 0.62-0.63 |
| `max_features=10000` | 10,000 | same 5/5 (other order) | same 5/5 | same 5/5 |
| `max_features=1000` | 1,000 | same 3/5, scores 0.53-0.68 | same 2/5, scores 0.72-0.77 | same 5/5 (other order), scores 0.72-0.77 |
| `max_features=200` | 200 | same 1/5, scores 0.76-0.88 | same 0/5, scores 0.90-1.00 | same 4/5, scores 0.81-0.89 |

What I noticed:
- Without stop words, "of" and "in" count in the score. The off-topic paragraph about tax relief for NGOs ("...promote the use of Catalan") goes up from rank 3 to rank 1 of the Catalan query. The stop words help.
- `max_features=10000` removes half of the vocabulary (the rarest words), but the words of my queries are frequent enough to stay, so the results hardly change.
- With 1,000 words, "kindergarten" is already removed; with 200 words, "judicial" too. The kindergarten query becomes only "Finnish", and the scores go up to 0.72-1.00 (a perfect score!) for results about Finnish newspapers or Tatar classes. A high score does not mean a good result any more: the scores of different settings cannot be compared.
- With a small vocabulary, the Catalan query keeps good results: "Catalan" weighs more relative to the other words. But this would fail with queries that use rarer words (names of places, of laws...), as the kindergarten query shows.
- Conclusion: I keep the default setting (`stop_words="english"`, no `max_features`).
- On the smaller versions of the corpus, the conclusions were the same. With Spain + Sweden only, the vocabulary had 8,637 words, so `max_features=10000` removed nothing.

### (b) `--top-k` argument
`baseline_search.py` now accepts `--top-k` (default: 5), for example `python baseline_search.py "courts" --top-k 10`.

### (c) `qwen2.5:3b` compared with `qwen2.5:1.5b`
Command: `python llm_check.py "<question>" --model qwen2.5:3b` (`llm_check.py` now accepts a question and a `--model`; without arguments it still asks the TF-IDF question to `qwen2.5:1.5b`).

Time capsule question (3 runs with `qwen2.5:3b`):
1. Says it has no access to the report. Calls Meänkieli "the minority Sami language of Sweden" (wrong: Meänkieli is a Finnic language, close to Finnish, not a Sami language). Adds that Swedish pre-schools are called "fullskolan" (invented: the Swedish word is *förskola*).
2. Says it has no information. Calls Meänkieli "the Finnish language variety spoken by the Meänkielistä people in Sweden" (close to correct, but "Meänkielistä people" is invented: the speakers are the Tornedalians).
3. Says it has no information, calls Meänkieli "the language spoken by Finnish-Swedes in Sweden" (wrong), and suggests that evaluations are made by "UNESCO, OECD, or local educational authorities, rather than specific committees named 'Committee of Experts'" (wrong: the Committee of Experts of the Charter exists).

Default question ("Explain TF-IDF in two sentences."): both models give a correct general idea. The 3b answer describes IDF as "how much it differs across different documents", which is less precise than the 1.5b answer ("how common that word is across all documents").

Comparison:
- The 3b answers are longer and more fluent, and they never refuse as briefly as the 1.5b answer of run 1. They try to help (they suggest where to look).
- But they contain more invented facts: the more the model writes, the more it hallucinates (a Swedish word, a people, a wrong language family). Neither model knows the Charter or the Committee of Experts, and both send the user to Swedish authorities instead of the Council of Europe.
- Neither model can answer the question without the corpus. This supports the RAG plan for Week 5.
- Size and speed: 1.9 GB for 3b against 986 MB for 1.5b. For the time capsule question, 3b took 2.1-3.0 s and 1.5b 0.5-1.7 s (2 runs each, model already loaded; the time depends a lot on the length of the answer).

#### Summary of the time capsule question (hard question)

| Model | Run | Answers the question? | Errors in the answer |
|---|---|---|---|
| 1.5b | 1 | no (short refusal) | none |
| 1.5b | 2 | no | Meänkieli placed in Finland; Committee of Experts "from Sweden" |
| 1.5b | 3 | no | "copyright infringement" (the reports are public) |
| 3b | 1 | no | Meänkieli called a Sami language; invented word "fullskolan" |
| 3b | 2 | no | invented "Meänkielistä people" |
| 3b | 3 | no | Meänkieli spoken by "Finnish-Swedes"; denies that a "Committee of Experts" exists |

#### Easier questions
The time capsule question is too specific: both models refuse. So I asked two easier, more general questions, 3 times to each model. The full answers are in the appendix at the end of this file.

Correct answers, from the executive summaries of the reports in the corpus:
- Sweden (7th and 8th reports): the Charter entered into force on 1 June 2000. Sweden protects **Sami, Finnish, Meänkieli** ([Part III](../GLOSSARY.md#part-ii-and-part-iii)) and **Romani Chib, Yiddish** (Part II).
- Spain (4th and 5th reports): the Charter entered into force in 2001. Part III covers **Basque** (Basque Country, Navarre), **Catalan** (Catalonia, Balearic Islands), **Valencian** (Valencia), **Galician** (Galicia) and **Aranese** (Occitan of the Aran Valley, Catalonia). Asturian, Leonese, Aragonese, Amazigh, Caló etc. are only under Part II.

Question 1: `"Which regional or minority languages does Sweden protect under the European Charter for Regional or Minority Languages?"`

| Model | Run | Correct languages (out of 5) | Wrong or invented languages | Knows that Sweden is a party to the Charter? |
|---|---|---|---|---|
| 1.5b | 1 | 3: Sami, Finnish, Yiddish | none | unclear ("not known to have fully protected them") |
| 1.5b | 2 | 1: Sami | Faroese, Manx, Cornish, Ladin, Occitan, "Kven Sami"; "18 languages since 2016" | yes |
| 1.5b | 3 | 3: Sami, Finnish, Yiddish | Swedish, Occitan, Hungarian, Albanian, Russian; Inari and Skolt Sami (spoken in Finland) | yes |
| 3b | 1 | 1: Sami | none, but "Sami Parliament in Gällivare" (it is in Kiruna) | **no** ("does not directly apply to Sweden") |
| 3b | 2 | 2: Sami, Finnish | "Värmlandian" (a Swedish dialect) | **no** ("Sweden has not acceded"; the Charter "covers mainly former Soviet Union member states") |
| 3b | 3 | 2: Sami, Finnish | none | **no** ("Sweden is not one of the countries that have signed and ratified") |

Question 2: `"Which languages are protected in Spain under Part III of the European Charter for Regional or Minority Languages?"`

| Model | Run | Correct languages (out of 5) | Wrong or invented languages | Knows that Spain is a party to the Charter? |
|---|---|---|---|---|
| 1.5b | 1 | 3: Basque, Catalan, Galician | none, but says Catalan and Galician are "not specifically protected by the Charter" | unclear |
| 1.5b | 2 | 3: Catalan, Basque, Aranese (Occitan) | Asturian/Leonese (only Part II); calls it the "Brussels Charter" | yes |
| 1.5b | 3 | 3: Catalan, Basque, Valencian | Breton and Corsican (France has not ratified); "Cervera" as another name of Valencian | unclear |
| 3b | 1 | 4: Basque, Catalan, Valencian, Galician | none, but invents "Bizi Gazteek" as a name of the Basque Country | **no** ("Spain is not a signatory country") |
| 3b | 2 | 4: Catalan, Valencian (Valencian Community), Basque, Galician | none | **no** ("Spain is not a party") |
| 3b | 3 | 4: Catalan, Galician, Basque, Valencian | "Berber" (Amazigh is only Part II, in Melilla, not "in the north") | contradicts itself (signed, but "not party to Part III") |

What I noticed:
- With easier questions, both models answer instead of refusing. They know the main languages: Sami and Finnish for Sweden; Basque, Catalan and Galician for Spain.
- No answer is complete. No run mentions Meänkieli or Romani Chib for Sweden. Aranese appears only once (1.5b, run 2).
- The 1.5b model invents many wrong languages (Faroese, Manx, Cornish, Breton...: languages of other countries), and its answers change a lot from one run to the next.
- The 3b model invents fewer languages and is more stable (4/5 for Spain in each run), but in all 6 runs it says something false about the Charter itself: Sweden and Spain "are not parties" (5 runs), or Spain is "not party to Part III" (1 run). This is worse for a user, because it is said with confidence.
- For my project, the most useful facts (which country, which language, which Part, which year) are exactly the facts that the models get wrong. A RAG system with the corpus should do better: these facts are in the first paragraph of each executive summary.

## Appendix: full LLM answers to the easier questions

Generated with `python llm_check.py "<question>" --model <model>`, without the corpus. These answers are summarised in the tables of extension (c).

### Question 1: "Which regional or minority languages does Sweden protect under the European Charter for Regional or Minority Languages?"

#### `qwen2.5:1.5b`, run 1

Sweden protects the use and development of several regional and minority languages, but it is not known to have fully protected them through the full scope of the European Charter for Regional or Minority Languages. This charter aims to ensure that regions within member states that lack official language recognition can develop their language as part of cultural preservation and community interests.

Sweden has recognized a number of dialects, accents, and minority languages but may not necessarily be under direct protection through this specific protocol. Some of these include:

- Sámi (a Sami group in northern Sweden)
- Finnish
- Yiddish

However, it is important to note that the effectiveness of language protection can vary depending on a country's legal framework and its implementation. It would be best to consult official documents or contact the relevant authorities for the most accurate and up-to-date information on specific protections within each region in Sweden.

#### `qwen2.5:1.5b`, run 2

Sweden has protected 18 regional and minority languages under the European Charter for Regional or Minority Languages since 2016. The officially recognized languages include:

- Sami (Northern Sami, Southern Sami)
- Faroese
- Manx (Guernésiais)
- Cornish
- Ladin
- Occitan
- Sámi (Kven) (Sami language from Lapland)

These languages have official status in their respective regions within Sweden.

#### `qwen2.5:1.5b`, run 3

Sweden has several protected languages and regional languages within its borders as part of its commitment to linguistic diversity. These include:

1. Swedish (Svenska): The official language of Sweden, spoken by the majority.

2. Finnish (Finska): A minority language in parts of Northern Sweden that is recognized for protection due to historical ties and usage among certain populations.

3. Sami languages (Lappariska) - These include northern dialects:
   - Inari Sami (Inarimaa Lappara)
   - Skolt Sami
   - Kwapenlilla Sami

4. Yiddish: This Jewish language, which is not officially recognized but has been protected by the European Charter for Regional or Minority Languages due to its historical significance and presence in Sweden.

5. Other minority languages with some level of protection:
   - Occitan (Occitan)
   - Hungarian
   - Albanian
   - Russian

The European Charter for Regional or Minority Languages is a document that recognizes the right of communities within EU member states to have their own regional or minority language written down and taught in schools. Sweden has chosen these languages as examples for its commitment to preserving linguistic diversity across the country.

#### `qwen2.5:3b`, run 1

The European Charter for Regional or Minority Languages does not directly apply to Sweden as it is primarily designed to support regional and minority language policies within EU member states. However, Sweden has some existing legal frameworks that do provide protection for certain minority languages.

Sweden officially recognizes Swedish (the national language) but also protects Sami (Lappish), which is the only indigenous people of Sweden and holds official status as an official minority language. The Sami Parliament in Gällivare represents the interests of the Sami people. The government of Sweden has also implemented measures to support and protect the cultural identity and rights of the Sami, including the preservation of their language and culture.

While Swedish does not implement a European Charter for Regional or Minority Languages directly, it respects and supports minority languages through its own mechanisms.

#### `qwen2.5:3b`, run 2

The European Charter for Regional or Minority Languages is not applicable to Sweden because it only covers countries that have signed and ratified the charter, which includes mainly former Soviet Union member states, as well as some small countries like Malta. As of my last update, Sweden has not acceded to this treaty.

Sweden does support a number of regional languages within its borders, however:

1. **Sami Language (Sámi)**: The Sami are indigenous people who have lived in northern Scandinavia for centuries. They speak several dialects of the Sami language or Lappish, and their culture and traditions are protected by Swedish law.

2. **Finnish**: While not a minority language under European standards, Finlandia (as it is sometimes called) is recognized as an important cultural element in Sweden's northern regions, particularly among indigenous groups like the Skolt Sami.

3. **Värmlandian (Swedish dialect)**: Although it isn't considered a minority language internationally, Värmlandian is still preserved and taught in schools to maintain local heritage.

For more detailed information on languages within Sweden, you might consult national Swedish legislation or governmental resources focused on regional and linguistic diversity in the country.

#### `qwen2.5:3b`, run 3

The European Charter for Regional or Minority Languages is not applicable to Sweden, as Sweden is not one of the countries that have signed and ratified this charter. The charter was adopted in 1992 by the Council of Europe but it's not legally binding for all its signatories.

Sweden does protect some minority languages such as Finnish (spoken primarily in the northern part of the country) and Sami (also known as Lappish, spoken mainly in Lapland). However, these protections are within Sweden’s national legislation rather than under an international charter. The government provides official recognition for these linguistic minorities through various means, including language rights and educational support programs.

### Question 2: "Which languages are protected in Spain under Part III of the European Charter for Regional or Minority Languages?"

#### `qwen2.5:1.5b`, run 1

Spain has several regions with distinct linguistic and cultural identities that are recognized in the context of its regional charters, including those mentioned in the question. However, it's important to note that the European Charter for Regional or Minority Languages is more commonly associated with language protection regulations outside of Europe.

In Spain:

- **Basque**: The Basque Language (Euskara) has legal protections under various laws due to its distinct nature and status as a minority language.
- **Catalan** and **Galician**: While not specifically protected by the European Charter for Regional or Minority Languages, these languages have regional charters that provide some level of recognition and protection from discrimination.
- **Galego**: The Galician Language (Galego) has legal protections similar to those provided under other regional laws in Spain.

It's worth noting that while these languages are protected by various local regulations, the European Charter for Regional or Minority Languages, which is a more formal document dealing with minority language protection across Europe and internationally, does not directly apply to all of Spain’s regions. The legal protections and recognition vary depending on each region's unique laws and treaties.

If you're interested in specific details about these protections, it would be best to consult the official laws or regulations from Spanish governmental bodies related to regional languages.

#### `qwen2.5:1.5b`, run 2

Under the European Charter for Regional or Minority Languages (also known as the Brussels Charter), several regional and minority languages have specific protection within Spain, including:

1. Catalan: The charter guarantees official recognition, use, education, and cultural promotion for Catalan.

2. Basque: It provides similar protections to those in Catalan, ensuring its language rights under the charter.

3. Occitan: This also has special provisions recognized by the charter regarding its linguistic status.

4. Aranese: This is a dialect of Occitan with specific regulations.

5. Asturian/Leonese: These languages have protections that include education, use, and cultural promotion under this charter.

These languages are protected as "autonomous" or "minority" in Spain due to the European Charter for Regional or Minority Languages, which aims to ensure these languages receive adequate recognition, support, and protection.

#### `qwen2.5:1.5b`, run 3

The European Charter for Regional or Minority Languages recognizes 24 official regional and minority languages in Europe, including many that are spoken outside Europe but within Spanish territories. These include:

1. Breton (in France)
2. Catalan (in Spain)
3. Corsican (in France)

However, it's important to note that these recognize the use of a language as "official," not necessarily its preservation or protection under Spanish law.

In Spain specifically:
- The Basque language is recognized and officially promoted by the government.
- The Valencian Community has the status of a Region with the ability to promote and develop its official language, Valencian (or Cervera in some instances), which is recognized by the European Charter for Regional or Minority Languages.

The Spanish Constitution guarantees the use of Basque in public services, education, media, etc. While not mentioned explicitly in Part III of the European Charter, it aligns with Spanish legal framework regarding regional languages and their promotion.

#### `qwen2.5:3b`, run 1

Part III of the European Charter for Regional or Minority Languages (ECRML) applies to specific regions and minority groups within Europe that have their own language tradition and cultural identity.

Spain is not a signatory country to the European Charter for Regional or Minority Languages (ECRML). The ECRML has been adopted by several European Union member states, but Spain does not have any protected languages under this charter. 

In Spain, however, there are minority languages that receive some level of protection under national laws and regulations rather than international charters. These include:

1. **Basque** (Euskera): It is the main language in the Basque Country (Bizi Gazteek) and enjoys special recognition within Spanish law.
2. **Catalan** (Valencian/Català): Officially recognized as one of Spain's national languages, it has a wide degree of autonomy in Catalonia, Valencia, and Balearic Islands.
3. **Galician** (Galego/Galiza): Officially recognized as an autonomous community language within the Community of Galicia.

For more detailed information on specific legal frameworks protecting these minority languages, you may need to consult Spanish national laws or relevant governmental documents.

#### `qwen2.5:3b`, run 2

Part III of the European Charter for Regional or Minority Languages specifically protects regional and minority languages within EU member states that have signed and ratified the charter. The language protections vary from country to country, even among those who have ratified the charter.

Spain is not a party to the European Charter for Regional or Minority Languages, so it does not directly benefit from its provisions. However, some of the protected languages in Spain under national law include:

1. Catalan - Officially recognized and has official status alongside Spanish (Castilian) in Catalonia, the Valencian Community, and the Balearic Islands.
2. Basque - Official language of the Basque Country, an administrative region in the northern part of Spain with autonomous status.
3. Galician - Official language of the Autonomous Community of Galicia.

It's important to note that while these languages are protected at a national level within their respective regions and communities, they do not receive protection through Part III of the European Charter for Regional or Minority Languages due to Spain not being a party to this specific treaty.

#### `qwen2.5:3b`, run 3

Part III of the European Charter for Regional or Minority Languages (ECRML) is designed to protect and promote regional or minority language policies across Europe. However, it's important to note that the protection of minority languages varies based on the specific agreements entered into by each country party to the Charter.

Spain has a special relationship with Part III due to its significant number of regional and minority languages within its territory. Spain is one of the countries which have signed the European Charter for Regional or Minority Languages (ECRML), indicating their commitment to protecting and promoting these languages.

In Spain, under Part III of the ECRML, several languages are officially recognized as "co-official" alongside Spanish: Catalan, Galician, Basque, Valencian (a dialect of Catalan spoken in the autonomous community of Valencia), and Berbers (spoken by some communities in the north of the country). 

However, it's important to clarify that Spain is not party to Part III of the ECRML as a whole; rather, specific provisions related to these protected languages are recognized within their respective regions. Each language has its own status and protections granted through national laws or autonomous community statutes.

Therefore, when referring specifically to the protection of minority languages under the European Charter for Regional or Minority Languages in Spain, you would be looking at the specific provisions concerning Catalan, Galician, Basque, Valencian, and Berber.
