"""
Week 2, step 3: enrich a sample of the corpus with a pretrained model.

Task: zero-shot classification. For each text, the model chooses the domain of
the Charter it is about. The domains are the articles of Part III:
8 education, 9 courts, 10 administration, 11 media, 12 culture,
13 economic and social life, 14 cooperation with other countries.
Article 7 (objectives and principles) is not a label: it is a summary of all
the other domains, so the model chose it for almost every text in our tests.

Sample (Spain and Sweden):
- 20 verdicts per article: their domain is their article, so we can measure
  the accuracy of the model without annotating anything by hand;
- 30 paragraphs, annotated by hand in results/paragraph_domains.csv.

The reference (column gold_domain) is the domain the text is about, not the
article it is filed under in the report. Example: the teaching of Yiddish in
Sweden is filed under Article 7 (Yiddish is only covered by Part II), but its
domain is education (8). Other values: "7" for the general principles
(non-discrimination, mutual understanding, advisory bodies), "none" for a text
about no domain (procedure, background, a sentence without context).
The article given by the headings of the report is kept in the column
heading_article.

If results/paragraph_domains.csv exists, its paragraphs are the sample, so
that the sample does not change when the corpus is downloaded again.

The result is saved in results/domain_sample.csv.

Run with:  python enrich_corpus.py   (about 4 minutes on a CPU)

Week 3, test sample: the prompts of the LLM were written by looking at its
mistakes on the Spain and Sweden sample, so its results on this sample are too
optimistic. A second sample, made the same way on two other countries
(Finland and the United Kingdom), is only used to test the prompts:
           python enrich_corpus.py --test
It is saved in results/domain_test.csv. The first run also writes the 30
paragraphs to annotate in results/paragraph_domains_test.csv (column
gold_domain empty, the heading of the report as a hint); after the annotation,
run it again.
"""

import argparse
import csv
import os
import random

from transformers import pipeline

MODEL = "valhalla/distilbart-mnli-12-9"
OUTPUT_FILE = "results/domain_sample.csv"
ANNOTATION_FILE = "results/paragraph_domains.csv"
COUNTRIES = ["ESP", "SWE"]
VERDICTS_PER_ARTICLE = 20
N_PARAGRAPHS = 30

# One label per domain (= article of Part III): the title of the article in
# the text of the Charter. These titles gave the best accuracy among the three
# wordings tested in label_test.py. We save the number in the CSV: the labels
# can change later without changing the reference.
LABELS = {
    "8": "education",
    "9": "judicial authorities",
    "10": "administrative authorities and public services",
    "11": "media",
    "12": "cultural activities and facilities",
    "13": "economic and social life",
    "14": "transfrontier exchanges",
}

# The domain of each label (the same dictionary, the other way round)
DOMAIN_OF_LABEL = {label: domain for domain, label in LABELS.items()}

# Load the model once (the first run downloads it)
classifier = pipeline("zero-shot-classification", model=MODEL)


def classify_domain(text):
    """Return the domain (e.g. "8"), its label and the score of the best domain."""
    result = classifier(text, candidate_labels=list(LABELS.values()),
                        hypothesis_template="This text is about {}.")
    # The labels are sorted from the best score to the worst
    best_label = result["labels"][0]
    best_score = result["scores"][0]
    return DOMAIN_OF_LABEL[best_label], best_label, best_score


# The code below only runs with "python enrich_corpus.py",
# not when another script imports classify_domain()
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true")  # test sample
    args = parser.parse_args()
    if args.test:
        COUNTRIES = ["FIN", "GBR"]
        OUTPUT_FILE = "results/domain_test.csv"
        ANNOTATION_FILE = "results/paragraph_domains_test.csv"

    # Loaded here, so that importing classify_domain() does not load the corpus
    from load_corpus import ds

    # The same random sample at each run
    random.seed(0)

    # Group the verdicts by article. Many undertakings have the same text
    # for different languages: we keep each text only once.
    verdicts_by_article = {article: [] for article in LABELS}
    seen = set()
    for row in ds:
        if row["type"] != "verdict" or row["country"] not in COUNTRIES:
            continue
        article = row["article"].split(".")[0]  # "8.1.aiii" -> "8"
        if article in LABELS and row["undertaking"] not in seen:
            seen.add(row["undertaking"])
            verdicts_by_article[article].append(row)

    sample = []
    for article, rows in verdicts_by_article.items():
        # Article 14 may have fewer different texts than we ask for
        n = min(VERDICTS_PER_ARTICLE, len(rows))
        sample += random.sample(rows, n)

    # The paragraphs: the annotated ones if the annotation file exists,
    # otherwise a new random sample (to be annotated by hand)
    gold_of_paragraph = {}
    if os.path.exists(ANNOTATION_FILE):
        with open(ANNOTATION_FILE, encoding="utf-8") as f:
            for line in csv.DictReader(f):
                gold_of_paragraph[line["doc_id"]] = line["gold_domain"]
        sample += [row for row in ds if row["doc_id"] in gold_of_paragraph]
    else:
        paragraphs = [row for row in ds
                      if row["type"] == "paragraph" and row["country"] in COUNTRIES]
        new_paragraphs = random.sample(paragraphs, N_PARAGRAPHS)
        sample += new_paragraphs
        # The file to annotate by hand: fill in the column gold_domain
        with open(ANNOTATION_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["doc_id", "gold_domain", "heading_article", "text"])
            for row in new_paragraphs:
                writer.writerow([row["doc_id"], "", row["article"], row["text"]])
        print(f"Paragraphs to annotate saved in {ANNOTATION_FILE}")

    os.makedirs("results", exist_ok=True)
    # Number of texts and of correct answers, for each type of document
    n_texts = {"verdict": 0, "paragraph": 0}
    n_correct = {"verdict": 0, "paragraph": 0}
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["doc_id", "country", "type", "text", "heading_article",
                         "gold_domain", "predicted_domain", "predicted_label",
                         "score"])
        for i, row in enumerate(sample):
            if row["type"] == "verdict":
                # For a verdict, we classify the text of the undertaking only
                text = row["undertaking"]
                gold = row["article"].split(".")[0]
            else:
                text = row["text"]
                gold = gold_of_paragraph.get(row["doc_id"], "")  # "" = not annotated yet
            domain, label, score = classify_domain(text)
            writer.writerow([row["doc_id"], row["country"], row["type"], text,
                             row["article"], gold, domain, label, round(score, 3)])
            if gold:
                n_texts[row["type"]] += 1
                if domain == gold:
                    n_correct[row["type"]] += 1
            print(f"[{i + 1}/{len(sample)}] {domain:>2} ({score:.2f}) {text[:70]}")

    print(f"Saved {len(sample)} rows in {OUTPUT_FILE}")
    for doc_type in ["verdict", "paragraph"]:
        if n_texts[doc_type]:
            print(f"Accuracy on the {doc_type}s: {n_correct[doc_type]}/{n_texts[doc_type]} "
                  f"({n_correct[doc_type] / n_texts[doc_type]:.0%})")
