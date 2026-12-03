import unittest
from unittest.mock import Mock, mock_open

from health_model import load_training_data
from main import app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_model_notes_and_health(self):
        self.assertIn(b"Offline evaluation", self.client.get("/about").data)
        self.assertEqual(self.client.get("/healthz").json, {"status": "ok"})

    def test_sample_case_reaches_model_output_from_form(self):
        response = self.client.post("/predict", data={"example": "skin"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Fungal infection", response.data)
        self.assertIn(b"4 of 4 selected symptoms overlap", response.data)
        self.assertIn(b'value="itching" checked', response.data)
        self.assertIn(b"CDC ringworm prevention", response.data)
        self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_submitted_case_displays_overview_diet_exercise_and_care(self):
        response = self.client.post("/predict", data={
            "symptoms": ["abdominal_pain", "acidity", "belly_pain", "bloody_stool", "congestion", "constipation"],
        })
        self.assertEqual(response.status_code, 200)
        for expected in (
            b"Hemorrhoids",
            b"2 of 6 selected symptoms overlap",
            b"Condition overview",
            b"Diet &amp; nutrition",
            b"Exercise &amp; activity",
            b"Precautions &amp; care",
            b"NIDDK diet and hemorrhoids",
            b"NIDDK signs of gastrointestinal bleeding",
        ):
            self.assertIn(expected, response.data)

    def test_limited_overlap_still_displays_general_resources(self):
        response = self.client.post("/predict", data={"symptoms": "itching"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Limited symptom overlap", response.data)
        self.assertIn(b"MedlinePlus nutrition", response.data)
        self.assertIn(b"CDC physical activity guide", response.data)
        self.assertNotIn(b"Fungal infection", response.data)

    def test_form_rejects_unknown_ids_and_preserves_valid_checks(self):
        response = self.client.post("/predict", data={"symptoms": ["itching", "unknown"]})
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"symptom IDs are unknown", response.data)
        self.assertIn(b'value="itching" checked', response.data)

    def test_api_uses_catalog_ids_and_accepts_legacy_ids(self):
        catalog = self.client.get("/api/v1/symptoms").json["symptoms"]
        self.assertIn("dischromic_patches", {option["id"] for option in catalog})
        response = self.client.post("/api/v1/predict", json={
            "symptoms": [" Itching ", "skin_rash", "itching", "dischromic _patches"],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(response.json["condition"], "Fungal infection")
        self.assertEqual(response.json["symptoms"], ["itching", "skin_rash", "dischromic_patches"])

    def test_api_withholds_label_for_sparse_or_unrelated_input(self):
        for symptoms in (["itching"], ["coma", "blackheads"]):
            with self.subTest(symptoms=symptoms):
                response = self.client.post("/api/v1/predict", json={"symptoms": symptoms})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json["status"], "limited_overlap")
                self.assertIsNone(response.json["condition"])

    def test_api_returns_json_errors_for_invalid_requests(self):
        cases = (
            ({"data": "not json"}, 415),
            ({"data": "{", "content_type": "application/json"}, 400),
            ({"data": " " * 17000, "content_type": "application/json"}, 413),
            ({"json": ["itching"]}, 400),
            ({"json": {"symptoms": []}}, 400),
            ({"json": {"symptoms": [12]}}, 400),
        )
        for kwargs, code in cases:
            with self.subTest(code=code, keys=kwargs.keys()):
                response = self.client.post("/api/v1/predict", **kwargs)
                self.assertEqual(response.status_code, code)
                self.assertIn("error", response.json)


class TrainingDataTests(unittest.TestCase):
    def test_loader_deduplicates_rows_and_removes_constant_features(self):
        source = Mock(open=mock_open(read_data="itching,constant,prognosis\n0,0,A\n0,0,A\n1,0,B\n"))
        data = load_training_data(source)
        self.assertEqual(data.raw_rows, 3)
        self.assertEqual(data.features, ("itching",))
        self.assertEqual(data.vectors.tolist(), [[0], [1]])
        self.assertEqual(data.labels.tolist(), ["A", "B"])

    def test_loader_rejects_conflicting_labels_for_one_profile(self):
        source = Mock(open=mock_open(read_data="itching,prognosis\n1,A\n1,B\n"))
        with self.assertRaisesRegex(ValueError, "conflicting labels"):
            load_training_data(source)
