# Training CV Report Guide

Reference for understanding the terminal output from `python train_cv.py` in `rocks/data/`.

## What the script does

`train_cv.py` trains a **Random Forest** to classify crystal photos into classes (default: top 10 by image count). It:

1. Picks crystal classes with the most images
2. Extracts numeric features per image (122 features: HSV histogram, shininess, LBP texture)
3. **Evaluates** the model with cross-validation
4. Prints per-class metrics and a confusion matrix
5. Trains a **final model on all data** and saves it to `rocks/models/crystal_rf_v1.joblib`

The CV numbers (~86% accuracy) are the honest estimate of generalization. The saved model may score slightly higher on training data because it saw every image.

---

## Example output sections

### Dataset summary

```
Selected classes:
 jasper: 48 images
 agate: 38 images
 ...
Loaded 252 images
Feature matrix shape: (252, 122)
```

| Term | Meaning |
|------|---------|
| **252 samples** | Images that successfully had features extracted |
| **122 features** | Each image becomes a row of 122 numbers |
| **Imbalanced classes** | jasper has 48 images, pyrite only 16 — affects macro vs weighted averages |

### Stratified K-Fold CV results

```
Fold 1: train_acc=0.985, test_acc=0.863, test_f1=0.866
...
Accuracy: 0.857 ± 0.027
Macro F1: 0.860 ± 0.026
```

| Term | Meaning |
|------|---------|
| **train_acc** | Accuracy on images the model was trained on in that fold |
| **test_acc** | Accuracy on the held-out fold |
| **test_f1** | Macro F1 on the held-out fold |
| **± 0.027** | Standard deviation across folds — score stability |

A large gap between train (~99%) and test (~86%) suggests **mild overfitting**.

### Classification report (out-of-fold)

```
                  precision    recall  f1-score   support
           agate       1.00      0.68      0.81        38
        amethyst       0.87      1.00      0.93        26
...
       macro avg       0.85      0.88      0.86       252
    weighted avg       0.87      0.86      0.86       252
```

**Out-of-fold** means each prediction comes from a model that did not train on that image.

| Column | Question it answers |
|--------|---------------------|
| **precision** | When the model says "agate", how often is it right? |
| **recall** | Of all real agates, how many did we find? |
| **f1-score** | Harmonic mean of precision and recall |
| **support** | Number of true images for that class |

| Summary row | Meaning |
|-------------|---------|
| **accuracy** | Overall fraction of correct predictions |
| **macro avg** | Per-class average, each class weighted equally |
| **weighted avg** | Per-class average weighted by class size (support) |

### Confusion matrix

```
[[26  2  2  0  2  2  0  0  2  2]
 [ 0 26  0  0  0  0  0  0  0  0]
 ...
```

- **Rows** = true label
- **Columns** = predicted label
- **Diagonal** = correct predictions
- **Off-diagonal** = mistakes (which classes get confused)

Class order follows scikit-learn's `LabelEncoder` (alphabetical):

| Index | Class |
|-------|-------|
| 0 | agate |
| 1 | amethyst |
| 2 | black_obsidian |
| 3 | carnelian |
| 4 | citrine |
| 5 | green_aventurine |
| 6 | jasper |
| 7 | pyrite |
| 8 | red_jasper |
| 9 | rose_quartz |

Example — agate row `[26, 2, 2, 0, 2, 2, 0, 0, 2, 2]`:

- 26 correctly predicted as agate
- 2 misclassified as amethyst, black_obsidian, citrine, green_aventurine, red_jasper
- Recall = 26/38 ≈ 0.68

---

## Cross-validation

**Cross-validation (CV)** estimates model performance without a separate held-out test set.

Instead of one split:

```
[Train on 80%] → [Test on 20%]  → one score
```

CV repeats with different splits and averages the results.

**Why use it:**

- Every image gets used for both training and testing (in rotation)
- More stable than a single random split
- Shows variance across folds (the ± value)

With 5 folds and 252 images, each fold trains on ~202 images and tests on ~50. Each image appears in the test set exactly once.

---

## Stratified K-Fold

**K-Fold** splits data into **K** parts (folds). Each fold takes one turn as the test set.

**Stratified** keeps roughly the **same class proportions** in every fold as in the full dataset.

Example: jasper is ~19% of all images (48/252). In each fold's test set, jasper should still be ~19%, not 0% or 50%.

This matters because random splits can accidentally put rare classes only in train or only in test.

The script uses **5 folds** by default (`--folds 5`), capped by the smallest class size. `shuffle=True` randomizes fold assignment (`random_state=42` for reproducibility).

---

## Key metrics

### Accuracy

Fraction of all predictions that are correct:

```
accuracy = correct predictions / total predictions
```

### Precision, recall, F1

For each class:

- **Precision** = of predictions labeled X, how many were really X?
- **Recall** = of all real X, how many did we find?
- **F1** = `2 × (precision × recall) / (precision + recall)`

### Macro F1

Compute F1 for each class, then take the **unweighted average**. Every class counts equally regardless of image count.

Useful when all classes matter equally, especially with imbalanced data.

### Macro avg vs weighted avg

| Type | How it averages |
|------|-----------------|
| **Macro** | Each class counts equally (pyrite = jasper) |
| **Weighted** | Larger classes influence the average more |

---

## Saved model artifact

After CV evaluation, the script trains on **all** data and saves:

```
rocks/models/crystal_rf_v1.joblib
```

Contents:

| Key | Purpose |
|-----|---------|
| `model` | Fitted Random Forest |
| `label_encoder` | Maps integers back to class names |
| `classes` | List of class names |
| `feature_fn` | Reminder to use `extract_crystal_features` at inference |

Use CV metrics when reporting model quality. The saved artifact is for production inference.

---

## Stratified Group K-Fold (optional)

The script includes `run_group_cv()` (currently commented out) using **StratifiedGroupKFold`. Images from the same listing (same background/lighting, parsed from filename) stay entirely in train or test — never split across both.

If group CV scores drop a lot vs normal CV, the model may be learning listing-specific cues rather than crystal appearance.

---

## Quick reference

| Term | One-line meaning |
|------|------------------|
| **Cross-validation** | Rotate train/test splits; average scores for a fair estimate |
| **K-Fold** | Split into K parts; each part gets one turn as test set |
| **Stratified** | Each fold keeps the same class mix as the full dataset |
| **Accuracy** | Percent of all predictions correct |
| **Precision** | Of predicted X, how many were really X? |
| **Recall** | Of real X, how many did we catch? |
| **F1** | Harmonic mean of precision and recall |
| **Macro avg** | Per-class average, all classes equal weight |
| **Weighted avg** | Per-class average weighted by image count |
| **Confusion matrix** | Grid showing which classes get mixed up |
| **Out-of-fold** | Prediction from a model that never saw that image during training |

---

## Running training

```bash
cd rocks/data
python3 train_cv.py
```

Optional flags:

```bash
python3 train_cv.py --top-n 10 --folds 5 --output ../models/crystal_rf_v1.joblib
python3 train_cv.py --classes "amethyst,jasper,agate"
```
