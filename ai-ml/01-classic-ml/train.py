"""Classic ML pipeline: compare several models on a tabular classification task.

Dataset: Breast Cancer Wisconsin (bundled with scikit-learn, no download needed).
Steps: split -> cross-validate candidates -> pick best by CV F1 -> evaluate once on
the held-out test set -> save metrics, plots and the trained pipeline.
"""
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)


def main():
    data = load_breast_cancer(as_frame=True)
    X, y = data.data, data.target
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED)

    candidates = {
        "logreg": Pipeline([("scale", StandardScaler()),
                            ("clf", LogisticRegression(max_iter=2000))]),
        "random_forest": Pipeline([("clf", RandomForestClassifier(
            n_estimators=300, random_state=SEED))]),
        "gradient_boosting": Pipeline([("clf", GradientBoostingClassifier(
            random_state=SEED))]),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    cv_scores = {}
    for name, pipe in candidates.items():
        scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1")
        cv_scores[name] = {"mean_f1": round(scores.mean(), 4), "std": round(scores.std(), 4)}
        print(f"{name:18s} CV F1 = {scores.mean():.4f} +/- {scores.std():.4f}")

    best_name = max(cv_scores, key=lambda n: cv_scores[n]["mean_f1"])
    best = candidates[best_name].fit(X_train, y_train)
    pred = best.predict(X_test)
    proba = best.predict_proba(X_test)[:, 1]

    test_metrics = {
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred),
        "recall": recall_score(y_test, pred),
        "f1": f1_score(y_test, pred),
        "roc_auc": roc_auc_score(y_test, proba),
    }
    test_metrics = {k: round(float(v), 4) for k, v in test_metrics.items()}
    print(f"\nBest model: {best_name}\nTest metrics: {test_metrics}")

    # Confusion matrix
    fig, ax = plt.subplots(figsize=(4, 4))
    ConfusionMatrixDisplay.from_predictions(
        y_test, pred, display_labels=data.target_names, ax=ax, colorbar=False)
    ax.set_title(f"Confusion matrix ({best_name})")
    fig.tight_layout()
    fig.savefig(OUT / "confusion_matrix.png", dpi=150)

    # Permutation importance (model-agnostic)
    imp = permutation_importance(best, X_test, y_test, n_repeats=10,
                                 random_state=SEED, scoring="f1")
    top = imp.importances_mean.argsort()[::-1][:10]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh([X.columns[i] for i in top][::-1], imp.importances_mean[top][::-1])
    ax.set_title("Top 10 features (permutation importance)")
    fig.tight_layout()
    fig.savefig(OUT / "feature_importance.png", dpi=150)

    joblib.dump(best, OUT / "model.joblib")
    (OUT / "metrics.json").write_text(json.dumps(
        {"best_model": best_name, "cv": cv_scores, "test": test_metrics}, indent=2))
    print(f"Saved results to {OUT.resolve()}")


if __name__ == "__main__":
    main()
