"""
Week 3, step 2: classify the domain of a text with the local LLM (Ollama),
with a validated JSON answer.

llm_classify(text) is the function the future app will import.

Run with:  python llm_enrich.py                 # the test documents below
Or:        python llm_enrich.py "your text"     # one text of your own
To try to make it fail (smaller model, no JSON mode, high temperature):
           python llm_enrich.py --model qwen2.5:1.5b --no-json-mode --temperature 1.5
Step 3, compare with the Week 2 pipeline on the same sample
(results/domain_sample.csv, 170 texts):
           python llm_enrich.py --compare
           python llm_enrich.py --compare --prompt v2   # another prompt version
The comparison is saved in results/llm_vs_pipeline.csv (or
results/llm_vs_pipeline_v2.csv for another prompt version), and the
agreement per category is printed.
On the test sample (Finland and United Kingdom, results/domain_test.csv,
made with python enrich_corpus.py --test):
           python llm_enrich.py --compare --test --prompt v2
The comparison is saved in results/llm_vs_pipeline_test_v2.csv.
With a JSON schema instead of format="json" (extension (d)):
           python llm_enrich.py --schema
"""

import argparse
import csv
import json

import ollama

import prompts
from prompts import DOMAINS, PROMPT_V1

MODEL = "qwen2.5:3b"
PROMPT = PROMPT_V1
TEMPERATURE = 0
JSON_MODE = True  # ask Ollama for a JSON answer (format="json")
USE_SCHEMA = False  # extension (d): give Ollama a JSON schema instead

# The JSON schema of a valid answer: an object with one key "domain", whose
# value must be one of the keys of DOMAINS
SCHEMA = {
    "type": "object",
    "properties": {"domain": {"type": "string", "enum": list(DOMAINS)}},
    "required": ["domain"],
}
SAMPLE_FILE = "results/domain_sample.csv"   # sample of Week 2
TEST_SAMPLE_FILE = "results/domain_test.csv"  # Finland and United Kingdom
OUTPUT_FILE = "results/llm_vs_pipeline.csv"


def validate(answer):
    """Return the domain if the answer is a valid JSON object, else None.

    A valid answer is a JSON object with a key "domain" whose value is one of
    the keys of DOMAINS ("8" to "14" or "none"). A number (8) is accepted as
    the string "8".
    """
    try:
        data = json.loads(answer)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or "domain" not in data:
        return None
    domain = str(data["domain"]).strip().lower()
    if domain in DOMAINS:
        return domain
    return None


def llm_classify(text: str, retries: int = 2) -> dict:
    """Classify the domain of the Charter that a text is about, with a local LLM.

    The text is sent to the model qwen2.5:3b through Ollama, with the prompt
    PROMPT_V1 of prompts.py, temperature 0 (the same text always gets the same
    answer) and format="json". The model must choose one of the seven domains
    of Part III of the Charter (the articles 8 to 14: education, judicial
    authorities, administrative authorities and public services, media,
    cultural activities and facilities, economic and social life,
    transfrontier exchanges) or "none" for a text about no specific domain.

    The answer must be a JSON object {"domain": "<key>"} whose key is "8" to
    "14" or "none". If it is not, the model is shown its invalid answer and
    asked again, up to `retries` more times. The function never raises an
    exception: if Ollama does not answer, or if no valid answer is received,
    it returns the domain "unknown". Ollama must be running, with the model
    downloaded (ollama pull qwen2.5:3b).

    Args:
        text: the text to classify, for example a paragraph or a verdict of
            the corpus (field "text"). English only.
        retries: how many times to ask again after an invalid answer
            (default 2, so at most 3 calls to the model).

    Returns:
        A dictionary with:
        - "domain": "8" to "14", "none", or "unknown" if no valid answer;
        - "label": the official title of the domain (for example
          "education"), or "unknown";
        - "attempts": the number of calls to the model (1 to retries + 1);
        - "error": only when the domain is "unknown", the reason.
        Example: {"domain": "8", "label": "education", "attempts": 1}

    Known limitations (tests on 140 verdicts and 30 paragraphs on Spain and
    Sweden, notes/week_3.md):
        - Right for 79% of the verdicts but only 43% of the paragraphs (the
          zero-shot pipeline of enrich_corpus.py: 78% and 60%).
        - The word "administrative" pulls texts towards domain 10: 11 of 20
          judicial undertakings ("proceedings concerning administrative
          matters", "statutory texts") are classified as administration, and
          a worked example in the prompt (PROMPT_V2) makes it even worse.
        - Teaching at university or of history and culture is often classified
          as culture (12) instead of education (8); PROMPT_V2 fixes most of
          these mistakes.
        - In practice, it never answers "none" for a paragraph of a report,
          even about procedure; it only did for texts outside the corpus
          ("Yes.", a recipe). The domain "7" (general principles) is not a
          possible answer.
        - A paragraph whose domain is only given by its heading in the report
          ("The Committee of Experts is not in a position to conclude [...]")
          cannot be classified correctly.
        - Temperature 0 is almost, but not completely, deterministic.
    """
    messages = [{"role": "user", "content": PROMPT.format(text=text)}]
    answer = ""
    for attempt in range(1, retries + 2):  # first try + retries
        try:
            response = ollama.chat(
                model=MODEL,
                messages=messages,
                format=SCHEMA if USE_SCHEMA else "json" if JSON_MODE else "",
                options={"temperature": TEMPERATURE, "num_predict": 30},
            )
        except Exception as error:  # Ollama not running, unknown model...
            return {"domain": "unknown", "label": "unknown",
                    "attempts": attempt, "error": str(error)}
        answer = response["message"]["content"]
        domain = validate(answer)
        if domain is not None:
            return {"domain": domain, "label": DOMAINS[domain],
                    "attempts": attempt}
        # With temperature 0, the same question gives the same wrong answer,
        # so the retry shows the model its answer and asks again.
        messages += [
            {"role": "assistant", "content": answer},
            {"role": "user", "content":
                'This answer is not valid. Answer only with a JSON object '
                '{"domain": "<key>"}, where <key> is one of: '
                + ", ".join(DOMAINS) + "."},
        ]
    return {"domain": "unknown", "label": "unknown", "attempts": retries + 1,
            "error": f"no valid answer, last one: {answer!r}"}


def compare(version, test=False):
    """Classify the Week 2 sample (or the test sample) with the LLM and
    compare with the pipeline."""
    sample_file = TEST_SAMPLE_FILE if test else SAMPLE_FILE
    with open(sample_file, encoding="utf-8") as f:
        sample = list(csv.DictReader(f))

    rows = []
    for number, row in enumerate(sample, start=1):
        result = llm_classify(row["text"])
        rows.append({
            "doc_id": row["doc_id"],
            "type": row["type"],
            "gold_domain": row["gold_domain"],
            "pipeline_prediction": row["predicted_domain"],
            "llm_prediction": result["domain"],
            "agree": row["predicted_domain"] == result["domain"],
            "attempts": result["attempts"],
            "text": row["text"],
        })
        print(f"{number}/{len(sample)}", end="\r")

    output_file = OUTPUT_FILE
    if test:
        output_file = output_file.replace(".csv", "_test.csv")
    if version != "v1":
        output_file = output_file.replace(".csv", f"_{version}.csv")
    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} rows in {output_file} (prompt {version})")

    # Agreement between the two systems, then accuracy of each one
    agree = sum(row["agree"] for row in rows)
    print(f"Agreement rate: {agree}/{len(rows)} ({agree / len(rows):.0%})")
    for doc_type in ["verdict", "paragraph"]:
        # Paragraphs not annotated yet (no reference) are left out
        subset = [row for row in rows
                  if row["type"] == doc_type and row["gold_domain"]]
        if not subset:
            continue
        for system in ["pipeline", "llm"]:
            correct = sum(row[system + "_prediction"] == row["gold_domain"]
                          for row in subset)
            print(f"Accuracy of the {system} on the {doc_type}s: "
                  f"{correct}/{len(subset)} ({correct / len(subset):.0%})")

    # Agreement per category (the reference domain), to see where the two
    # systems diverge
    print("Agreement per category (reference domain):")
    for domain in list(DOMAINS) + ["7"]:
        subset = [row for row in rows if row["gold_domain"] == domain]
        if subset:
            agree = sum(row["agree"] for row in subset)
            print(f"  {domain:>4}: {agree}/{len(subset)} ({agree / len(subset):.0%})")


# Test documents: a verdict, a paragraph, and two strange texts
TEST_TEXTS = {
    # Verdict, Article 8 (education)
    "SWE_8th_ER_MIN-LANG(2022)16E_s3_v69":
        "Eighth evaluation report on Sweden, Meänkieli, article 8.1.aiii "
        "(make available pre-school education in Meänkieli or a substantial "
        "part of pre-school education in Meänkieli at least to those pupils "
        "whose families so request and whose number is considered "
        "sufficient): the Committee of Experts considers this undertaking "
        "partly fulfilled (change since the previous report: no change).",
    # Paragraph, Article 13 (economic and social life), no domain word in it
    "ES-4th-ER-CM-2015-147E_s4_p640":
        "880. The Committee of Experts is not in a position to conclude on "
        "the fulfilment of this undertaking and asks the authorities to "
        "provide more specific information in the following periodical report.",
    # Very short text
    "very short": "Yes.",
    # Off-topic text
    "off-topic": "Preheat the oven to 180 degrees and bake the cake for "
                 "35 minutes.",
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("text", nargs="?")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--temperature", type=float, default=TEMPERATURE)
    parser.add_argument("--no-json-mode", action="store_true")
    parser.add_argument("--schema", action="store_true")  # JSON schema
    parser.add_argument("--prompt", default="v1")  # version of the prompt
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--test", action="store_true")  # test sample
    args = parser.parse_args()
    MODEL = args.model
    TEMPERATURE = args.temperature
    JSON_MODE = not args.no_json_mode
    USE_SCHEMA = args.schema

    PROMPT = getattr(prompts, "PROMPT_" + args.prompt.upper())

    if args.compare:
        compare(args.prompt, args.test)
    else:
        texts = {"your text": args.text} if args.text else TEST_TEXTS
        for name, text in texts.items():
            result = llm_classify(text)
            print(f"{name}: {text[:70]}...")
            print("  " + json.dumps(result, ensure_ascii=False))
