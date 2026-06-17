#extract features, run stratified cv, print reports, train model, save artifact
import argparse
import os
import warnings

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import (
    StratifiedGroupKFold,
    StratifiedKFold,
    cross_validate,
    cross_val_predict,
)
from sklearn.preprocessing import LabelEncoder

from dataset import DATASET_DIR, list_class_counts, load_dataset, select_top_classes
from feature_extraction import extract_crystal_features

# Resolve paths relative to this script so it works from any working directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
DEFAULT_OUTPUT = os.path.join(PROJECT_ROOT, "rocks", "models", "crystal_rf_v1.joblib")

#create a random forest tuned for small datasets
# max_depth=8: limist overfitting when having few images per class
#min_samples_leaf=2: each leaf needs at least 2 samples 
#class_weight="balanced": helps when classes have different image counts

def build_model():
    return RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
    )

#convert image paths into a numeric feature matrix X and label vector y
#for each image, calls extract_crystal_features() which returns 1d vector (hsv histogram, shineness, lbp texture)
#skips unreadable images
def build_feature_matrix(paths, labels, groups):
    X_list, y_list, group_list = [], [], []

    for path, label, group in zip(paths, labels, groups):
        feats = extract_crystal_features(path)
        if feats is None:
            warnings.warn(f"Could not read {path}, skipping")
            continue
        X_list.append(feats)
        y_list.append(label)
        group_list.append(group)

    if not X_list:
        raise ValueError("No feature extracted. Check image paths and opencv install")

    #stack all feature vectors into a 2d array: (n_samples, n_features)
    X = np.vstack(X_list)

    #convert string lables into integers (amethyst -> 0)
    le = LabelEncoder()
    y = le.fit_transform(y_list)

    groups_arr = np.array(group_list)
    return X, y, groups_arr, le

#second evaluation (group aware cross validation)
#if accuracy drops alot vs normal cv, model might be memorizing background/lighting instead of rock
def run_group_cv(model, X, y, groups, n_splits):
    unique_groups = len(set(groups))
    if unique_groups < n_splits:
        print(
            f"\nSkipping group CV: only {unique_groups} groups "
            f"(need at least {n_splits})."
        )
        return

    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    splits = sgkf.split(X, y, groups)

    scores = cross_validate(
        model,
        X,
        y,
        cv=splits,
        scoring=["accuracy", "f1_macro"],
    )

    print("\n--- Stratified Group K-Fold CV ---")
    print(
        f"Accuracy: {scores['test_accuracy'].mean():.3f} "
        f"± {scores['test_accuracy'].std():.3f}"
    )
    print(
        f"Macro F1: {scores['test_f1_macro'].mean():.3f} "
        f"± {scores['test_f1_macro'].std():.3f}"
    )

def main():
    # --- CLI Arguments ---
    parser = argparse.ArgumentParser(description="Train crystal RF with cross-validation.")
    parser.add_argument("--dataset", default=DATASET_DIR, help="Path to crystal_dataset/")
    parser.add_argument("--top-n", type=int, default=10, help="Use top N classes by image count")
    parser.add_argument("--folds", type=int, default=5, help="Number of CV folds")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="Where to save the model")
    parser.add_argument(
        "--classes",
        default=None,
        help="Comma-separated class names (overrides --top-n)",
    )
    args = parser.parse_args()

    #Step 1: choose wich crystal classes to train on
    counts = list_class_counts(args.dataset)

    if args.classes:
        #manual override
        selected_classes = [c.strip() for c in args.classes.split(",") if c.strip()]
    else:
        #default: pick top N (10) classes with the most images
        selected_classes = select_top_classes(counts, n=args.top_n)

    print("Selected classes: ")
    for name in selected_classes:
        print(f" {name}: {counts.get(name, 0)} images")
    
    #Step 2: load image paths, labels, and groups
    paths, labels, groups = load_dataset(args.dataset, selected_classes)
    print(f"\nLoaded {len(paths)} images")

    #Step 3: extract features from every image
    X, y, groups_arr, le = build_feature_matrix(paths, labels, groups)
    print(f"Feature matrix shape: {X.shape}")  # e.g. (252, 121)

    #Step 4: set up cross validation
    #can't have more folds than the smallest class size
    #if class has 3 images, max 3 folds
    min_class_count = min(np.bincount(y))
    n_splits = min(args.folds, min_class_count)

    if n_splits < 2:
        raise ValueError(
            f"Need at least 2 images per class for cv. "
            f"Smallest class has {min_class_count}."
        )

    model = build_model()

    #StratifiedKFold keeps class proportions balanced
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)

    #cross validate trains and tests on each fold, retirns metrics
    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=["accuracy", "f1_macro"],
        return_train_score=True, #compare train vs test for overfitting
    )

    #Step 5: print cv resutls
    print("\n--- Stratified K-Fold CV Results ---")
    for i in range(n_splits):
        print(
            f"Fold {i + 1}: "
            f"train_acc={scores['train_accuracy'][i]:.3f}, "
            f"test_acc={scores['test_accuracy'][i]:.3f}, "
            f"test_f1={scores['test_f1_macro'][i]:.3f}"
        )
    
    print(
        f"\nAccuracy: {scores['test_accuracy'].mean():.3f} "
        f"± {scores['test_accuracy'].std():.3f}"
    )

    print(
        f"Macro F1: {scores['test_f1_macro'].mean():.3f} "
        f"± {scores['test_f1_macro'].std():.3f}"
    )

    #cross_val_predict gives 1 prediction per image fom its validation fold
    y_pred = cross_val_predict(model, X, y, cv=cv)

    print("\nClassification report (out-of-fold):")
    #per class precision, recall, F1: shows which crystals get confused
    print(classification_report(y, y_pred, target_names=le.classes_))

    print("Confusion matrix:")
    #rows = true class, columns = predicted class
    print(confusion_matrix(y, y_pred))

    #check for data leakage via similar listing photos
    #run_group_cv(model, X, y, groups_arr, n_splits)

    #Step 6: train final model on ALL data
    #cv for evaluation, saved model uses all images
    model.fit(X, y)

    #Step 7: save model for later use
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    artifact = {
        "model": model,                    # fitted Random Forest
        "label_encoder": le,               # maps integers back to class names
        "classes": list(le.classes_),      # e.g. ["amethyst", "citrine", ...]
        "feature_fn": "extract_crystal_features",  # reminder of which features to use
    }
    joblib.dump(artifact, args.output)
    print(f"\nSaved model to: {args.output}")

if __name__ == "__main__":
    main()

        


