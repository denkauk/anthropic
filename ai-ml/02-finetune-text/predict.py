"""Run the fine-tuned model: python predict.py "What a great movie!" """
import sys

from transformers import pipeline

clf = pipeline("text-classification", model="outputs/model")
for text in sys.argv[1:] or ["I loved it, brilliant acting.", "Boring and way too long."]:
    r = clf(text, truncation=True)[0]
    print(f"{r['label']:9s} {r['score']:.3f}  {text}")
