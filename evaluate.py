"""Evaluate the app's classifier with duplicates removed before splitting."""

import argparse
import json

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold

from health_model import ROOT, load_training_data, new_classifier

REPORT = ROOT / "model_report.json"
FOLDS = 5
SEED = 42
SPARSE_FEATURES = 3


def evaluate():
    data = load_training_data()
    features, labels = data.vectors, data.labels
    rng = np.random.default_rng(SEED)
    sparse = np.zeros_like(features)
    for index, row in enumerate(features):
        active = np.flatnonzero(row)
        keep = rng.choice(active, size=min(SPARSE_FEATURES, len(active)), replace=False)
        sparse[index, keep] = 1

    runs = {
        "majority_baseline": (DummyClassifier(strategy="most_frequent"), features),
        "linear_svc": (new_classifier(), features),
        "linear_svc_sparse": (new_classifier(), sparse),
    }
    splits = list(StratifiedKFold(n_splits=FOLDS, shuffle=True, random_state=SEED).split(features, labels))
    metrics = {}
    for name, (classifier, test_features) in runs.items():
        predictions = np.empty_like(labels)
        for train, test in splits:
            classifier.fit(features[train], labels[train])
            predictions[test] = classifier.predict(test_features[test])
        metrics[name] = {
            "accuracy": round(accuracy_score(labels, predictions), 4),
            "macro_f1": round(f1_score(labels, predictions, average="macro"), 4),
        }

    return {
        "raw_rows": data.raw_rows,
        "unique_profiles": len(labels),
        "condition_labels": len(np.unique(labels)),
        "active_features": len(data.features),
        "folds": FOLDS,
        "seed": SEED,
        "sparse_features": SPARSE_FEATURES,
        "metrics": metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Refresh the checked-in model report.")
    mode.add_argument("--check", action="store_true", help="Verify that the checked-in model report is current.")
    args = parser.parse_args()
    report = evaluate()
    output = json.dumps(report, indent=2) + "\n"
    if args.write:
        REPORT.write_text(output, encoding="utf-8")
    elif args.check and (not REPORT.is_file() or json.loads(REPORT.read_text(encoding="utf-8")) != report):
        parser.exit(1, "Model report is stale. Run python evaluate.py --write and review the changes.\n")
    print(output, end="")


if __name__ == "__main__":
    main()
