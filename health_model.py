"""Load the repository's symptom data and serve explainable demo predictions."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "dataset" / "Training.csv"
MIN_SHARED_SYMPTOMS = 2

FEATURE_IDS = {
    "dischromic _patches": "dischromic_patches",
    "fluid_overload.1": "fluid_overload",
    "foul_smell_of urine": "foul_smell_of_urine",
    "spotting_ urination": "spotting_urination",
}
SYMPTOM_LABELS = {
    "burning_micturition": "Burning during urination",
    "cold_hands_and_feets": "Cold hands and feet",
    "continuous_feel_of_urine": "Frequent urge to urinate",
    "dischromic_patches": "Discolored skin patches",
    "swelled_lymph_nodes": "Swollen lymph nodes",
    "swollen_extremeties": "Swollen extremities",
    "toxic_look_(typhos)": "Ill appearance",
}
CONDITION_LABELS = {
    "(vertigo) Paroymsal Positional Vertigo": "Benign paroxysmal positional vertigo",
    "Dimorphic hemmorhoids(piles)": "Hemorrhoids",
    "hepatitis A": "Hepatitis A",
    "Osteoarthristis": "Osteoarthritis",
    "Peptic ulcer diseae": "Peptic ulcer disease",
}


@dataclass(frozen=True)
class TrainingData:
    features: tuple[str, ...]
    vectors: np.ndarray
    labels: np.ndarray
    raw_rows: int


def load_training_data(path=DATA_FILE):
    with path.open(encoding="utf-8-sig", newline="") as file:
        header, *rows = csv.reader(file)

    target = header.index("prognosis")
    columns = [index for index in range(len(header)) if index != target]
    profiles = {}
    for row in rows:
        if len(row) != len(header) or any(row[index] not in {"0", "1"} for index in columns):
            raise ValueError("Expected a complete row with binary symptom features.")
        vector = tuple(int(row[index]) for index in columns)
        label = " ".join(row[target].split())
        if profiles.setdefault(vector, label) != label:
            raise ValueError("The training CSV contains conflicting labels for one symptom profile.")

    vectors = np.array(list(profiles), dtype=np.uint8)
    active = vectors.min(axis=0) != vectors.max(axis=0)
    features = tuple(FEATURE_IDS.get(header[index], header[index]) for index, keep in zip(columns, active) if keep)
    if len(set(features)) != len(features):
        raise ValueError("Active symptom feature IDs must be unique.")
    return TrainingData(features, vectors[:, active], np.array(list(profiles.values())), len(rows))


def new_classifier():
    return SVC(kernel="linear", break_ties=True)


class SymptomModel:
    def __init__(self, data):
        self.data = data
        self.classifier = new_classifier().fit(data.vectors, data.labels)
        self.symptoms = {name: SYMPTOM_LABELS.get(name, name.replace("_", " ").capitalize()) for name in data.features}
        self.options = [
            {"id": name, "label": label}
            for name, label in sorted(self.symptoms.items(), key=lambda item: item[1].casefold())
        ]

    def normalize(self, symptoms):
        if not isinstance(symptoms, list) or not all(isinstance(item, str) for item in symptoms):
            raise ValueError("Provide symptoms as a list of symptom IDs.")
        if not symptoms:
            raise ValueError("Select at least one symptom or try the sample case.")

        cleaned = [item.strip().lower() for item in symptoms]
        selected = list(dict.fromkeys(FEATURE_IDS.get(item, item) for item in cleaned))
        if any(item not in self.symptoms for item in selected):
            raise ValueError("One or more symptom IDs are unknown. Choose from the symptom list.")
        return selected

    def predict(self, symptoms):
        selected = set(symptoms)
        vector = np.array([name in selected for name in self.data.features], dtype=np.uint8)
        if len(selected) >= MIN_SHARED_SYMPTOMS:
            label = self.classifier.predict(vector.reshape(1, -1))[0]
            candidates = self.data.vectors[self.data.labels == label]
            overlap = (candidates & vector).sum(axis=1)
            union = (candidates | vector).sum(axis=1)
            best = np.argmax(overlap / union)
            if overlap[best] >= MIN_SHARED_SYMPTOMS:
                matched = [name for name, value in zip(self.data.features, candidates[best] & vector) if value]
                return {
                    "status": "pattern_found",
                    "condition": CONDITION_LABELS.get(label, str(label)),
                    "matched_symptoms": matched,
                    "symptoms": symptoms,
                }

        return {"status": "limited_overlap", "condition": None, "matched_symptoms": [], "symptoms": symptoms}
