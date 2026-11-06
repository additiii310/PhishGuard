
from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse
import joblib
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(
    BASE_DIR, "model", "phishguard_raw_url_model.pkl"
)

# Load the raw URL model
model_data = joblib.load(MODEL_PATH)
model = model_data["model"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/scan", methods=["POST"])
def scan_url():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "")

    if not isinstance(url, str):
        return jsonify({"error": "Please enter a valid URL."}), 400

    url = url.strip()

    if not url or len(url) > 2048:
        return jsonify({"error": "Please enter a valid URL."}), 400

    if not url.startswith(("http://", "https://")):
        return jsonify({
            "error": "URL must start with http:// or https://"
        }), 400

    parsed_url = urlparse(url)

    if not parsed_url.hostname:
        return jsonify({"error": "The URL has no valid hostname."}), 400

    try:
        # Raw URL model predicts directly from URL text
        prediction = int(model.predict([url])[0])

        # Class 1 means phishing in our app
        probabilities = model.predict_proba([url])[0]
        phishing_index = list(model.classes_).index(1)
        phishing_score = float(probabilities[phishing_index]) * 100

        result = (
            "Potential Phishing"
            if prediction == 1
            else "Legitimate"
        )

        if phishing_score >= 70:
            risk_level = "High Risk"
        elif phishing_score >= 40:
            risk_level = "Medium Risk"
        else:
            risk_level = "Low Risk"

        return jsonify({
            "message": "URL analysis completed",
            "url": url,
            "prediction": prediction,
            "result": result,
            "phishing_probability": round(phishing_score, 2),
            "risk_level": risk_level
        })

    except Exception:
        app.logger.exception("URL scan failed")
        return jsonify({
            "error": "Unable to analyze this URL."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
