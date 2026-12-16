"""
Week 3, step 1: see how the temperature and the seed change the answers of
the local LLM.

The same prompt is sent 9 times, in three blocks of 3:
  1. temperature 0
  2. temperature 1.0
  3. temperature 1.0 with a fixed seed
Each answer is limited to 60 tokens (option num_predict).

Run with:  python generation_check.py
Or with another model:  python generation_check.py --model qwen2.5:3b
"""

import argparse

import ollama

parser = argparse.ArgumentParser()
parser.add_argument("--model", default="qwen2.5:1.5b")
args = parser.parse_args()

# An undertaking of the corpus (8th evaluation report on Sweden, article 8.1.aiii)
PROMPT = (
    "Explain in two sentences what this undertaking of the European Charter "
    "for Regional or Minority Languages asks Sweden to do: "
    '"make available pre-school education in Meänkieli or a substantial part '
    "of pre-school education in Meänkieli at least to those pupils whose "
    'families so request and whose number is considered sufficient".'
)

# The three settings: (name of the block, options sent to Ollama)
SETTINGS = [
    ("Temperature 0", {"temperature": 0}),
    ("Temperature 1.0", {"temperature": 1.0}),
    ("Temperature 1.0, fixed seed (42)", {"temperature": 1.0, "seed": 42}),
]

print("Model:", args.model)
print("Prompt:", PROMPT)

for name, options in SETTINGS:
    print()
    print("=" * 70)
    print(name)
    print("=" * 70)
    for run in range(1, 4):
        response = ollama.chat(
            model=args.model,
            messages=[{"role": "user", "content": PROMPT}],
            options={**options, "num_predict": 60},  # at most 60 tokens
        )
        answer = response["message"]["content"].strip()
        print(f"\nRun {run}: {answer}")
