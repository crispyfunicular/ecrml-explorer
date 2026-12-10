"""
Week 2, step 2: run a pretrained sentiment model on sentences of our corpus.

The pipeline does three steps: tokenizer -> model -> labels.
The model was fine-tuned on SST-2 (English movie reviews), so it gives
POSITIVE or NEGATIVE, never neutral.

Run with:  python pipeline_check.py
(the first run downloads the checkpoint, about 270 MB)
"""

from transformers import pipeline

clf = pipeline("sentiment-analysis",
               model="distilbert-base-uncased-finetuned-sst-2-english")

examples = [
    "This module is surprisingly useful.",
    # Three real snippets from the corpus:
    # 4th report on Sweden (SWE-4th-ER-CM-2011-127E_s1_p37)
    "The Committee of Experts welcomes the adoption of these policies and looks "
    "forward to receiving more examples of how these public bodies have "
    "implemented their policy initiatives in the next periodical report.",
    # 6th report on Spain (SpainECRML6_en_s3_p15)
    "243. Articles 13.2.d and 13.2.e are not fulfilled as far as the state "
    "authorities are concerned, as safety instructions and information "
    "concerning the rights of consumers which fall under their competence are "
    "not made available in Basque.",
    # 6th report on Spain, verdict table (SpainECRML6_en_s3_v197)
    "SpainECRML6_en, Catalan in the Autonomous Community of Aragon, article "
    "7.1.c (resolute action to promote Catalan): the Committee of Experts "
    "considers this undertaking not fulfilled (change since the previous "
    "report: deterioration).",
]

for text in examples:
    result = clf(text, truncation=True)
    print(f"{result[0]['label']:>8} ({result[0]['score']:.3f}) {text[:80]}")
