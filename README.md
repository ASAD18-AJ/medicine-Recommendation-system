# Health Insight

Health Insight is a full-stack machine learning portfolio project for exploring how a symptom classifier behaves on a small, repetitive dataset. It includes a Flask web app, a JSON API, a model evaluation page, and a reproducible benchmark.

![Health Insight sample case showing matched symptoms and four health resource cards](docs/demo.webp)

## Try the demo

1. Click **Try sample case** to run a fictional skin-symptom profile. The model returns **Fungal infection** as the dataset label and highlights four symptoms shared with a training example.
2. Scroll to **Health resources** to see a condition overview, diet, exercise, and care sections with links to public health sources.
3. Clear the selection, choose just **Itching**, and run the model. The app reports **Limited symptom overlap** and shows general resources.
4. Open **Model & data** to compare full-profile performance with the three-symptom stress test.

The interface includes searchable checkboxes, removable selections, and optional voice input in compatible browsers. The form and sample case also work with JavaScript disabled.

## Run locally

Clone or download this repository and open its root folder. The commands below use Python 3.12.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app main run
```

**macOS or Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m flask --app main run
```

Open [the local demo](http://127.0.0.1:5000).

## Deploy on Render

Connect the repository to a Python web service and use these settings. Gunicorn uses the port Render provides through `PORT`. [Render’s Flask deployment guide](https://render.com/docs/deploy-flask)

| Setting | Value |
| --- | --- |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn main:app` |
| Health Check Path | `/healthz` |

## Model and architecture

Flask serves the Jinja interface and the versioned API. Both call the same prediction service. At startup, the service reads the bundled CSV, derives the feature order and labels, removes duplicates and one constant feature, and trains a linear support vector classifier (SVC). This keeps the model reproducible without requiring a serialized estimator at runtime. [scikit-learn SVC documentation](https://scikit-learn.org/1.6/modules/generated/sklearn.svm.SVC.html)

```mermaid
flowchart LR
    A[Browser form] --> C[Validate symptom IDs]
    B[JSON API] --> C
    C --> D[Encode binary vector]
    D --> E[Linear SVC]
    E --> F[Compare with closest profile for the predicted label]
    F --> G[Return label and overlap, or withhold the label]
```

The explanation uses Jaccard similarity to compare the input with training profiles for the predicted label. The demo displays a label when the closest profile shares at least two selected symptoms. The resulting overlap count describes that one comparison.

| File | Purpose |
| --- | --- |
| [`main.py`](main.py) | Flask routes, request validation responses, and API |
| [`health_model.py`](health_model.py) | CSV loading, feature encoding, classifier, and profile comparison |
| [`health_resources.py`](health_resources.py) | Condition references and educational diet, activity, and care cards |
| [`evaluate.py`](evaluate.py) and [`model_report.json`](model_report.json) | Reproducible evaluation and the report used by the model page |
| [`templates/`](templates) and [`static/`](static) | Server-rendered pages, styling, browser interactions, and hero artwork |
| [`tests/`](tests) and [CI workflow](.github/workflows/ci.yml) | Tests and model-report verification on Windows and Linux |

## Evaluation

[`dataset/Training.csv`](dataset/Training.csv) contains **4,920 rows**, **304 distinct symptom profiles**, **131 active features**, and **41 dataset labels**. Removing exact duplicates before splitting prevents identical vectors from appearing on both sides of a fold. The benchmark uses five stratified folds and computes accuracy and macro F1 from all out-of-fold predictions.

| Test setup | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Majority-class baseline | 3.3% | 0.002 |
| Linear SVC, full profiles | 100.0% | 1.000 |
| Linear SVC, up to three symptoms per test profile | 49.7% | 0.463 |

The stress test trains on full profiles and randomly retains up to three symptoms per held-out profile with a fixed seed. It measures the classifier before applying the overlap rule. Small variations of the same profile can still appear in separate folds, and there is no external clinical validation. The drop in accuracy shows how sensitive this benchmark is to input completeness within this dataset.

Run these checks with your virtual environment’s Python interpreter.

```bash
python -m unittest discover -s tests -v
python evaluate.py --check
```

Run `python evaluate.py --write` to regenerate the report after an intentional model or data change.

## API

| Method | Endpoint | Response |
| --- | --- | --- |
| `GET` | `/api/v1/symptoms` | Supported symptom IDs and display labels |
| `POST` | `/api/v1/predict` | Predicted dataset label, shared symptoms, and result status |
| `GET` | `/healthz` | App readiness response |

With the app running, try this PowerShell request.

```powershell
Invoke-RestMethod -Uri 'http://127.0.0.1:5000/api/v1/predict' `
  -Method Post -ContentType 'application/json' `
  -Body '{"symptoms":["itching","skin_rash"]}'
```

```json
{
  "condition": "Fungal infection",
  "matched_symptoms": ["itching", "skin_rash"],
  "notice": "Educational demo only. Model output is not a diagnosis or treatment recommendation.",
  "status": "pattern_found",
  "symptoms": ["itching", "skin_rash"]
}
```

`limited_overlap` returns a null `condition`. Invalid input returns `400`, oversized requests return `413`, and unsupported content types return `415`. These responses include an `error` message.

## Scope and data provenance

This is an educational demo for fictional symptom profiles. The web app and API do not store submitted symptoms, and prediction responses use `Cache-Control: no-store`. Optional voice input uses the browser’s speech recognition service, which may process audio externally.

The model is trained on `Training.csv`. The web app uses `description.csv` and links to MedlinePlus, NIDDK, NHLBI, and CDC for background and general education. The original medication, diet, and precaution tables remain research artifacts.

The supplied repository does not document the original source or redistribution license for the bundled dataset. Verify that provenance before redistributing the data or assigning it a license.

<details>
<summary>Hero artwork credit and generation prompt</summary>

[`static/hero-glass.webp`](static/hero-glass.webp) was generated with the built-in ImageGen tool.

> Use case: stylized-concept. Asset type: wide website hero artwork for Health Insight, a machine-learning portfolio project. Make a grounded, premium editorial 3D product render of one substantial translucent sea-glass medical plus sign with soft rounded corners, floating at a slight elegant diagonal above a matching low circular glass plinth. Fine etched orbital rings, a few tiny glass beads and subtle refracted shadows give the scene a technical, analytical feel. Position the sculpture in the right half, with substantially more visual density on the right. Use a smooth light mint background (#e6f4ee) that reaches all the way to the left edge, soft studio light, gentle highlights and richer deep jade glass edges. Landscape 3:2, edge-to-edge, quiet and tactile. No humans, text, logos, UI, borders, or watermark.

</details>
