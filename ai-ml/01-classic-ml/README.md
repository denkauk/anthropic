# 01 - Classic ML: model comparison on tabular data

Trains and compares Logistic Regression, Random Forest and Gradient Boosting on the
Breast Cancer Wisconsin dataset (built into scikit-learn).

## Method
1. Stratified 80/20 train/test split (the test set is used **once**, at the end).
2. 5-fold stratified cross-validation on the training set, metric: F1.
3. Best model by CV F1 is refit and evaluated on the test set.
4. Outputs: `metrics.json`, confusion matrix, permutation feature importance, saved model.

## Run
```bash
pip install -r requirements.txt
python train.py
```
Results go to `outputs/`.



