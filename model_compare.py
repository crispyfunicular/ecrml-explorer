"""
Week 2, extension: compare the four sizes of distilbart-mnli on the Step 3 task.

The card of valhalla/distilbart-mnli-12-1 compares four versions, with 12
encoder layers and 1, 3, 6 or 9 decoder layers, but only on MNLI. Here we test
them on the sample of results/domain_sample.csv (140 verdicts and 30 annotated
paragraphs), with the same labels as enrich_corpus.py, and we measure the time.
The scores are saved in results/model_sizes.csv.

Run with:  python model_compare.py   (about 20 minutes on a CPU; the first run
downloads the four models, about 4.6 GB)
"""

import csv
import time

from transformers import pipeline

from enrich_corpus import LABELS, DOMAIN_OF_LABEL

SAMPLE_FILE = "results/domain_sample.csv"
OUTPUT_FILE = "results/model_sizes.csv"
MODELS = ["valhalla/distilbart-mnli-12-1", "valhalla/distilbart-mnli-12-3",
          "valhalla/distilbart-mnli-12-6", "valhalla/distilbart-mnli-12-9"]

with open(SAMPLE_FILE, encoding="utf-8") as f:
    sample = list(csv.DictReader(f))

results = []
for model in MODELS:
    classifier = pipeline("zero-shot-classification", model=model)
    correct = {"verdict": 0, "paragraph": 0}
    total = {"verdict": 0, "paragraph": 0}
    start = time.time()
    for row in sample:
        output = classifier(row["text"], candidate_labels=list(LABELS.values()),
                            hypothesis_template="This text is about {}.")
        predicted = DOMAIN_OF_LABEL[output["labels"][0]]
        total[row["type"]] += 1
        if predicted == row["gold_domain"]:
            correct[row["type"]] += 1
    seconds_per_text = (time.time() - start) / len(sample)
    verdicts = correct["verdict"] / total["verdict"]
    paragraphs = correct["paragraph"] / total["paragraph"]
    results.append([model, round(verdicts, 3), round(paragraphs, 3),
                    round(seconds_per_text, 2)])
    print(f"{model}: verdicts {verdicts:.0%}, paragraphs {paragraphs:.0%}, "
          f"{seconds_per_text:.2f} s per text")

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["model", "accuracy_verdicts", "accuracy_paragraphs",
                     "seconds_per_text"])
    writer.writerows(results)
print(f"Saved {OUTPUT_FILE}")
