"""
Week 2, extension (c): compare an uncased and a cased tokenizer.

distilbert-base-uncased lowercases the text and removes the accents.
bert-base-cased keeps both. The NER model of extension (a)
(dslim/bert-base-NER) is built on bert-base-cased.

Run with:  python tokenizer_compare.py
"""

from transformers import AutoTokenizer

# Sentences from the corpus, with names of languages, places and bodies
SENTENCES = [
    "Make available pre-school education in Meänkieli.",
    "Basque in the Foral Community of Navarre.",
    "Catalan in the Autonomous Community of Aragon.",
    "The Sami Parliament and the Committee of Experts met in Umeå.",
    "Asturian is taught at the University of Oviedo.",
]

for name in ["distilbert-base-uncased", "bert-base-cased"]:
    tokenizer = AutoTokenizer.from_pretrained(name)
    print(f"== {name} (vocabulary size: {tokenizer.vocab_size})")
    for sentence in SENTENCES:
        tokens = tokenizer.tokenize(sentence)
        print(f"  {len(tokens):>2} tokens: {tokens}")
    print()
