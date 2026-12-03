"""
Load the corpus in memory and print three quick statistics.

Other scripts can reuse the two variables:
    from load_corpus import documents, ds

- ds        : a list of dictionaries (one per paragraph, with all the metadata)
- documents : a list of strings (only the text of each paragraph)

Both lists have the same order: documents[i] is the text of ds[i].
"""

import json

CORPUS_FILE = "data/ecrml_corpus.jsonl"

# Which States to keep (ISO codes, e.g. ["ESP", "SWE"]).
# An empty list means: keep the reports on all States.
COUNTRIES = []

# Read the file line by line: each line is one JSON object (one paragraph)
ds = []
with open(CORPUS_FILE, encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        if not COUNTRIES or row["country"] in COUNTRIES:
            ds.append(row)

# Keep only the text: this is what we will search and embed
documents = []
for row in ds:
    documents.append(row["text"])

print(f"Loaded {len(documents)} documents")

# Simple tokenisation: we split the text on spaces, so 1 token = 1 word
n_tokens = 0
for document in documents:
    n_tokens += len(document.split())

average = round(n_tokens / len(documents))
print(f"{len(documents)} documents, {n_tokens} tokens, {average} tokens/doc on average")
