"""
Week 3, extension (c): time the Week 2 pipeline and the LLM on the same
10 documents of the sample (5 verdicts and 5 paragraphs).

The models are loaded, and each system classifies one text before the timing
starts, so that the loading time is not counted.

Run with:  python time_check.py
"""

import csv
import time

from enrich_corpus import classify_domain  # loads the zero-shot pipeline
from llm_enrich import llm_classify

SAMPLE_FILE = "results/domain_sample.csv"

with open(SAMPLE_FILE, encoding="utf-8") as f:
    sample = list(csv.DictReader(f))
verdicts = [row["text"] for row in sample if row["type"] == "verdict"]
paragraphs = [row["text"] for row in sample if row["type"] == "paragraph"]
# 5 verdicts and 5 paragraphs, spread over the sample
texts = verdicts[::28][:5] + paragraphs[::6][:5]

# Warm-up: the first call of each system is slower
classify_domain(texts[0])
llm_classify(texts[0])

for name, function in [("Pipeline (distilbart-mnli-12-9)", classify_domain),
                       ("LLM (qwen2.5:3b)", llm_classify)]:
    start = time.perf_counter()
    for text in texts:
        function(text)
    seconds = time.perf_counter() - start
    print(f"{name}: {seconds:.1f} s for {len(texts)} documents, "
          f"{len(texts) / seconds:.2f} documents per second")
