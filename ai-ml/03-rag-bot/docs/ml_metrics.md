# Classification metrics

Accuracy is the share of correct predictions. It is misleading when classes are imbalanced.

Precision is the share of predicted positives that are truly positive. Recall is the share
of true positives that the model finds. F1 is the harmonic mean of precision and recall.

ROC AUC measures how well the model ranks positives above negatives across all thresholds.
A value of 0.5 means random guessing and 1.0 means perfect ranking.

## Validation
Use cross-validation to compare models and keep a separate test set that is evaluated only
once at the end. Looking at the test set repeatedly while tuning causes data leakage and
overly optimistic results.
