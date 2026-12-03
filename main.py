"""Flask entry point for the Health Insight portfolio demo."""

import json

from flask import Flask, jsonify, redirect, render_template, request, url_for
from werkzeug.exceptions import BadRequest

from health_model import MIN_SHARED_SYMPTOMS, ROOT, SymptomModel, load_training_data
from health_resources import load_condition_descriptions, result_resources

SAMPLE = ["itching", "skin_rash", "nodal_skin_eruptions", "dischromic_patches"]
PROJECT_URL = "https://github.com/ASAD18-AJ/medicine-Recommendation-system"
DEMO_NOTICE = "Educational demo only. Model output is not a diagnosis or treatment recommendation."


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    model = SymptomModel(load_training_data())
    descriptions = load_condition_descriptions()
    report = json.loads((ROOT / "model_report.json").read_text(encoding="utf-8"))

    def checker(selected=(), result=None, error=None, sample=False):
        return render_template(
            "index.html",
            options=model.options,
            labels=model.symptoms,
            selected=selected,
            result=result,
            resources=result_resources(result, descriptions) if result else None,
            error=error,
            sample=sample,
            min_shared=MIN_SHARED_SYMPTOMS,
        )

    @app.context_processor
    def project_context():
        return {"project_url": PROJECT_URL, "demo_notice": DEMO_NOTICE}

    @app.after_request
    def set_response_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        )
        if request.method == "POST" or request.path == "/api/v1/predict":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(413)
    def too_large(_error):
        message = "The request is too large. Submit symptom IDs only."
        if request.path.startswith("/api/"):
            return jsonify(error=message), 413
        return checker(error=message), 413

    @app.get("/")
    def index():
        return checker()

    @app.route("/predict", methods=["GET", "POST"])
    def predict():
        if request.method == "GET":
            return redirect(url_for("index", _anchor="checker"))
        sample = request.form.get("example") == "skin"
        submitted = SAMPLE if sample else request.form.getlist("symptoms")
        try:
            selected = model.normalize(submitted)
        except ValueError as error:
            valid = [item for item in submitted if item in model.symptoms]
            return checker(selected=valid, error=str(error)), 400
        return checker(selected=selected, result=model.predict(selected), sample=sample)

    @app.get("/about")
    def about():
        return render_template("about.html", report=report)

    @app.get("/contact")
    def contact():
        return render_template("contact.html")

    @app.get("/developer")
    @app.get("/blog")
    def project_notes():
        return redirect(url_for("about", _anchor="architecture"))

    @app.get("/healthz")
    def health():
        return jsonify(status="ok")

    @app.get("/api/v1/symptoms")
    def api_symptoms():
        return jsonify(symptoms=model.options)

    @app.post("/api/v1/predict")
    def api_predict():
        if not request.is_json:
            return jsonify(error="Send a JSON request with Content-Type application/json."), 415
        try:
            payload = request.get_json()
        except BadRequest:
            return jsonify(error="The request body contains invalid JSON."), 400
        try:
            selected = model.normalize(payload.get("symptoms") if isinstance(payload, dict) else None)
        except ValueError as error:
            return jsonify(error=str(error)), 400
        return jsonify(**model.predict(selected), notice=DEMO_NOTICE)

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
