# 02 - Fine-tuning a transformer for text classification

Fine-tunes `distilbert-base-uncased` on a subset of IMDB movie reviews (positive/negative)
with the Hugging Face `Trainer`.

## What it does
- Evaluates the model **before** fine-tuning (random classification head = baseline).
- Fine-tunes for N epochs, evaluates again on a held-out test subset.
- Saves the model, tokenizer and `metrics.json` (accuracy, F1 before vs after).

## Run
```bash
pip install -r requirements.txt
python finetune.py                      # 2000 train / 500 test samples, 2 epochs
python finetune.py --train-size 10000 --epochs 3   # better score, needs GPU
python predict.py "An absolute masterpiece."
```
Rough expectation: ~50% accuracy before, ~85-90% after (varies with subset size and seed).
On CPU the default run takes a while; a free Colab/Kaggle GPU makes it a few minutes.




