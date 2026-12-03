"""
Baseline search engine: TF-IDF + cosine similarity.

Run with:  python baseline_search.py "your query"
Show more (or fewer) results:  python baseline_search.py "your query" --top-k 10
"""

import argparse

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from load_corpus import documents, ds

# Read the arguments given in the terminal:
# the query, and how many results we show (5 if --top-k is not given)
parser = argparse.ArgumentParser()
parser.add_argument("query")
parser.add_argument("--top-k", type=int, default=5)
args = parser.parse_args()

query = args.query
print(f'Query: "{query}"')

# Learn the vocabulary of the corpus and turn each document into a vector.
# stop_words="english" removes very common words ("the", "of", "and"...)
vectorizer = TfidfVectorizer(stop_words="english")
document_vectors = vectorizer.fit_transform(documents)

# Turn the query into a vector, with the same vocabulary
query_vector = vectorizer.transform([query])

# Compare the query with every document: one score per document
scores = cosine_similarity(query_vector, document_vectors)[0]

# Sort the document indexes from the best score to the worst, keep the top k
best_indexes = scores.argsort()[::-1][:args.top_k]

for rank, index in enumerate(best_indexes, start=1):
    row = ds[index]  # the metadata of this document
    print()
    print(f"{rank}. (score {scores[index]:.3f}) {row['report_title']} - "
          f"{row['text'][:200]}...")
