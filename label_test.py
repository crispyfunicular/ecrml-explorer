"""
Week 2, extension (b): test several wordings of the zero-shot labels.

The model and the texts stay the same (the sample of results/domain_sample.csv:
140 verdicts and 30 annotated paragraphs). Only the words of the labels change.
The scores are saved in results/label_wordings.csv.

Run with:  python label_test.py   (about 6 minutes on a CPU)
"""

import csv

from transformers import pipeline

SAMPLE_FILE = "results/domain_sample.csv"
OUTPUT_FILE = "results/label_wordings.csv"

# Three wordings of the same seven domains (articles 8 to 14)
WORDINGS = {
    # The titles of the articles in the text of the Charter (now used in enrich_corpus.py)
    "official titles": {
        "8": "education",
        "9": "judicial authorities",
        "10": "administrative authorities and public services",
        "11": "media",
        "12": "cultural activities and facilities",
        "13": "economic and social life",
        "14": "transfrontier exchanges",
    },
    # Everyday words (the first labels used in enrich_corpus.py)
    "everyday words": {
        "8": "teaching and schools",
        "9": "courts and judicial proceedings",
        "10": "administrative authorities and public services",
        "11": "television, radio and newspapers",
        "12": "cultural activities",
        "13": "economic and social life",
        "14": "cooperation with other countries",
    },
    # A description with examples of what each article is about
    "descriptions": {
        "8": "schools, teachers, universities and language courses",
        "9": "courts, judges, trials and legal texts",
        "10": "public administration, civil servants, official documents and place names",
        "11": "television, radio, newspapers, films and journalists",
        "12": "culture, libraries, museums, theatres, books and translation",
        "13": "companies, banks, hospitals, retirement homes and consumers",
        "14": "contacts and agreements with neighbouring countries",
    },
}

classifier = pipeline("zero-shot-classification", model="valhalla/distilbart-mnli-12-1")

# The sample, with its reference (gold_domain)
with open(SAMPLE_FILE, encoding="utf-8") as f:
    sample = list(csv.DictReader(f))

results = []
for name, labels in WORDINGS.items():
    domain_of_label = {label: domain for domain, label in labels.items()}
    correct = {"verdict": 0, "paragraph": 0}
    total = {"verdict": 0, "paragraph": 0}
    for row in sample:
        output = classifier(row["text"], candidate_labels=list(labels.values()),
                            hypothesis_template="This text is about {}.")
        predicted = domain_of_label[output["labels"][0]]
        total[row["type"]] += 1
        if predicted == row["gold_domain"]:
            correct[row["type"]] += 1
    for doc_type in ["verdict", "paragraph"]:
        accuracy = correct[doc_type] / total[doc_type]
        results.append([name, doc_type, correct[doc_type], total[doc_type],
                        round(accuracy, 3)])
        print(f"{name:>16} | {doc_type:>9}: {correct[doc_type]}/{total[doc_type]} "
              f"({accuracy:.0%})")

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["wording", "type", "correct", "total", "accuracy"])
    writer.writerows(results)
print(f"Saved {OUTPUT_FILE}")
