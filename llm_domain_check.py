"""
Week 2, extension (d): ask the local LLM (Ollama) to do the Step 3 task.

The same task as enrich_corpus.py: choose the domain of the Charter a text is
about, among the same seven domains. By default, we use the first 5 annotated paragraphs
whose domain is one of the seven, and compare the answers of the LLM with the
zero-shot pipeline and with the reference.

Run with:  python llm_domain_check.py
Or with another model:  python llm_domain_check.py --model qwen2.5:3b
Or on more paragraphs:  python llm_domain_check.py --n 25
"""

import argparse
import csv
import re

import ollama

SAMPLE_FILE = "results/domain_sample.csv"

DOMAINS = {
    "8": "education",
    "9": "judicial authorities (courts)",
    "10": "administrative authorities and public services",
    "11": "media",
    "12": "cultural activities and facilities",
    "13": "economic and social life",
    "14": "transfrontier exchanges",
}

parser = argparse.ArgumentParser()
parser.add_argument("--model", default="qwen2.5:1.5b")
parser.add_argument("--n", type=int, default=5)  # number of paragraphs
args = parser.parse_args()

# The first n annotated paragraphs whose domain is one of the seven
with open(SAMPLE_FILE, encoding="utf-8") as f:
    rows = [row for row in csv.DictReader(f)
            if row["type"] == "paragraph" and row["gold_domain"] in DOMAINS]
rows = rows[:args.n]

# The list of domains, written in the prompt: "8: education", ...
domain_list = "\n".join(f"{number}: {name}" for number, name in DOMAINS.items())

llm_correct = 0
pipeline_correct = 0
for row in rows:
    prompt = ("Here is a paragraph from a report on the European Charter for "
              "Regional or Minority Languages.\n\n"
              f"Paragraph: {row['text']}\n\n"
              "Which domain of the Charter is this paragraph about? "
              f"Choose one:\n{domain_list}\n\n"
              "Answer with the number only.")
    response = ollama.chat(model=args.model,
                           messages=[{"role": "user", "content": prompt}])
    answer = response["message"]["content"]
    # Keep the first number of the answer (the model may add words)
    match = re.search(r"\d+", answer)
    llm_domain = match.group(0) if match else "?"

    llm_correct += llm_domain == row["gold_domain"]
    pipeline_correct += row["predicted_domain"] == row["gold_domain"]
    print(f"gold {row['gold_domain']:>2} | LLM {llm_domain:>2} | "
          f"pipeline {row['predicted_domain']:>2} | {row['text'][:60]}")

print(f"{args.model}: {llm_correct}/{len(rows)} | "
      f"zero-shot pipeline: {pipeline_correct}/{len(rows)}")
