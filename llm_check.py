"""
Check that the local LLM (Ollama) answers a prompt from Python.

Before running: install Ollama and download the model with
    ollama pull qwen2.5:1.5b

Run with:  python llm_check.py
Or ask your own question, with another model if you want:
    python llm_check.py "your question" --model qwen2.5:3b
"""

import argparse

import ollama

# Read the arguments given in the terminal (both are optional)
parser = argparse.ArgumentParser()
parser.add_argument("question", nargs="?",
                    default="Explain TF-IDF in two sentences.")
parser.add_argument("--model", default="qwen2.5:1.5b")
args = parser.parse_args()

# Send one message to the model and wait for the full answer
response = ollama.chat(
    model=args.model,
    messages=[{"role": "user", "content": args.question}],
)

# The answer is a dictionary: the text is in response["message"]["content"]
print(response["message"]["content"])
