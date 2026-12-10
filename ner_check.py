"""
Week 2, extension (a): a second pipeline, named entity recognition (NER).

The model finds names of places (LOC), organisations (ORG), persons (PER)
and other names (MISC) in the 30 paragraphs annotated in Step 3.
Question: could it help the project, for example to find the territory
(Catalonia, Navarre...) a paragraph is about?

Run with:  python ner_check.py
"""

import csv
from collections import Counter

from transformers import pipeline

ANNOTATION_FILE = "results/paragraph_domains.csv"

# aggregation_strategy="simple" glues the subword pieces back into whole names
ner = pipeline("ner", model="dslim/bert-base-NER", aggregation_strategy="simple")

# The doc_id of the 30 annotated paragraphs
with open(ANNOTATION_FILE, encoding="utf-8") as f:
    ids = {line["doc_id"] for line in csv.DictReader(f)}

from load_corpus import ds

paragraphs = [row for row in ds if row["doc_id"] in ids]

# Count each (entity type, name) pair over the 30 paragraphs
counts = Counter()
for row in paragraphs:
    for entity in ner(row["text"]):
        counts[(entity["entity_group"], entity["word"])] += 1

for entity_type in ["LOC", "ORG", "PER", "MISC"]:
    names = [(name, n) for (t, name), n in counts.most_common() if t == entity_type]
    print(f"{entity_type} ({len(names)} different): {names[:12]}")
