"""
Week 3: the prompts of the LLM for my project's task.

Task (the same as the Week 2 pipeline in enrich_corpus.py): choose the domain
of the Charter a text of the corpus is about. The domains are the articles
of Part III (8 to 14), with the official titles of the articles, plus "none"
for a text about no domain (procedure, background, general principles).

The prompt has four parts:
  1. role and context: who the model is and where the text comes from;
  2. task: what to do with the text, and the list of possible answers;
  3. constraints: what to do in unclear cases;
  4. output format: the exact JSON object to return.
The text comes right after the context, before the task. In my first tests
the text was at the end, and qwen2.5:3b classified a text on pre-school
education as "transfrontier exchanges" or "administrative authorities".

The text is inserted with PROMPT_V1.format(text=...).
"""

# The possible answers: number of the article -> official title in the Charter
DOMAINS = {
    "8": "education",
    "9": "judicial authorities",
    "10": "administrative authorities and public services",
    "11": "media",
    "12": "cultural activities and facilities",
    "13": "economic and social life",
    "14": "transfrontier exchanges",
    "none": "no specific domain (procedure, background, general principles)",
}

# The list written in the prompt: "- 8: education", ...
DOMAIN_LIST = "\n".join(f"- {key}: {name}" for key, name in DOMAINS.items())

PROMPT_V1 = (
    # 1. Role and context
    "You are an expert in language rights. You read the evaluation reports "
    "of the European Charter for Regional or Minority Languages, in which a "
    "Committee of Experts checks whether a State keeps its undertakings.\n\n"
    "Text: {text}\n\n"
    # 2. Task
    "Which domain of public life is this text about? Choose one "
    "domain among:\n" + DOMAIN_LIST + "\n\n"
    # 3. Constraints
    "Choose the domain of the main subject of the text, not of a word that "
    "only appears in it. If the text is about no specific domain, choose "
    '"none".\n\n'
    # 4. Output format
    'Answer only with a JSON object: {{"domain": "<key>"}}, where <key> is '
    "one of: " + ", ".join(DOMAINS) + "."
)

# Version 2: the same prompt, with three worked examples, one for each kind of
# error of PROMPT_V1 on the Week 2 sample (Step 3):
# - judicial texts with the words "administrative matters" (LLM: 10);
# - paragraphs on the teaching of a language at university (LLM: 12);
# - paragraphs about the reporting procedure, with no domain (LLM: 10).
# The examples are paragraphs of the reports on Sweden and Spain that are not
# in the sample, so that the model cannot recognise a text it has to classify.
# The judicial example is a paragraph and not an undertaking: the text of an
# undertaking is the same for each language, so it would be in the sample.
EXAMPLES = (
    "Examples:\n"
    'Text: "115. The above considerations concerning criminal proceedings '
    "(see paragraphs 108-110 above) also apply to proceedings before courts "
    "concerning administrative matters. The Committee of Experts considers "
    'therefore that this undertaking is also only formally fulfilled." '
    '-> {{"domain": "9"}}\n'
    'Text: "747. According to the information made available to the Committee '
    "of Experts, Royal Decree 661/1988 of 24 June introduced Valencian in the "
    "entrance examination to universities, university colleges and higher "
    "technical schools located in Valencia. It also appears that some "
    'universities offer a degree in Valencian." -> {{"domain": "8"}}\n'
    'Text: "4. This report is based on the political and legal situation '
    "prevailing at the time of the Committee of Experts’ on-the-spot visit to "
    "Spain in January 2024. This evaluation report was adopted by the "
    'Committee of Experts on 18 June 2024." -> {{"domain": "none"}}\n\n'
)

# The examples come after the task and the constraints, just before the
# output format, so that the text to classify stays near the beginning.
PROMPT_V2 = PROMPT_V1.replace(
    "Answer only with a JSON object",
    EXAMPLES + "Answer only with a JSON object",
)

# Version 3 (extension (a)): PROMPT_V1 with only one constraint reworded, the
# one about "none". With PROMPT_V1, the LLM never answered "none" for a
# paragraph of a report, even about the reporting procedure (Step 3).
CONSTRAINT_V1 = 'If the text is about no specific domain, choose "none".'
CONSTRAINT_V3 = (
    "If the text is not about one of these seven domains, for example if it "
    "describes the reporting procedure, the work of the Committee of Experts "
    'or the general situation of a State, choose "none".'
)
PROMPT_V3 = PROMPT_V1.replace(
    "If the text is about no specific domain, choose "
    '"none".', CONSTRAINT_V3)
