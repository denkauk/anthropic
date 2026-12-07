"""Fine-tune DistilBERT for binary sentiment classification (IMDB subset).

Runs on CPU (slow) or GPU. Defaults use a small subset so it finishes quickly.
    python finetune.py --train-size 2000 --test-size 500 --epochs 2
"""
import argparse
import json
from pathlib import Path

import numpy as np
from datasets import load_dataset
from sklearn.metrics import accuracy_score, f1_score
from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                          DataCollatorWithPadding, Trainer, TrainingArguments,
                          set_seed)

MODEL = "distilbert-base-uncased"


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return {"accuracy": accuracy_score(labels, preds), "f1": f1_score(labels, preds)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-size", type=int, default=2000)
    ap.add_argument("--test-size", type=int, default=500)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--max-length", type=int, default=256)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="outputs")
    args = ap.parse_args()

    set_seed(args.seed)
    out = Path(args.out)
    out.mkdir(exist_ok=True)

    ds = load_dataset("imdb")
    train = ds["train"].shuffle(seed=args.seed).select(range(args.train_size))
    test = ds["test"].shuffle(seed=args.seed).select(range(args.test_size))

    tok = AutoTokenizer.from_pretrained(MODEL)
    enc = lambda b: tok(b["text"], truncation=True, max_length=args.max_length)
    train = train.map(enc, batched=True)
    test = test.map(enc, batched=True)

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL, num_labels=2, id2label={0: "NEGATIVE", 1: "POSITIVE"},
        label2id={"NEGATIVE": 0, "POSITIVE": 1})

    targs = TrainingArguments(
        output_dir=str(out / "checkpoints"),
        num_train_epochs=args.epochs,
        learning_rate=args.lr,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size * 2,
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="no",
        logging_steps=50,
        report_to="none",
        seed=args.seed,
    )
    trainer = Trainer(model=model, args=targs, train_dataset=train, eval_dataset=test,
                      data_collator=DataCollatorWithPadding(tok),
                      compute_metrics=compute_metrics)

    before = trainer.evaluate()  # baseline: classification head is untrained
    trainer.train()
    after = trainer.evaluate()

    trainer.save_model(str(out / "model"))
    tok.save_pretrained(str(out / "model"))
    report = {"args": vars(args),
              "before_finetuning": {k: float(v) for k, v in before.items() if k.startswith("eval_")},
              "after_finetuning": {k: float(v) for k, v in after.items() if k.startswith("eval_")}}
    (out / "metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
