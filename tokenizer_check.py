"""
Week 2, step 1: see how a transformer tokenizer reads sentences of our corpus.

We use the tokenizer of the distilbert-base-uncased model (WordPiece).
For each sentence, we print the words, the tokens, and the token ids.

Run with:  python tokenizer_check.py

Example of output (for the first sentence):

    'Make available pre-school education in Meänkieli.'
      6 words -> 11 tokens: ['make', 'available', 'pre', '-', 'school', 'education', 'in', 'mean', '##kie', '##li', '.']
      ids: [101, 2191, 2800, 3653, 1011, 2082, 2495, 1999, 2812, 11602, 3669, 1012, 102]

    Vocabulary size: 30522
"""

from transformers import AutoTokenizer

# Three sentences from the corpus (shortened). They contain names of
# languages and places that are rare in general English texts.
SENTENCES = [
    "Make available pre-school education in Meänkieli.",
    "The Committee of Experts considers this undertaking partly fulfilled.",
    "Basque in the Foral Community of Navarre.",
]

# Download the tokenizer the first time, then read it from the local cache
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")

for sentence in SENTENCES:
    words = sentence.split()
    tokens = tokenizer.tokenize(sentence)  # the subword pieces
    ids = tokenizer.encode(sentence)       # the numbers the model receives
    print(repr(sentence))
    print(f"  {len(words)} words -> {len(tokens)} tokens: {tokens}")
    print(f"  ids: {ids}")
    print()

print("Vocabulary size:", tokenizer.vocab_size)
