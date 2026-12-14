import sqlite3
from datetime import datetime
import re
import os
import joblib

from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "phishguard.db")
MODEL_PATH = os.path.join(BASE_DIR, "model", "phishguard_raw_url_model.pkl")


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                prediction INTEGER NOT NULL,
                result TEXT NOT NULL,
                phishing_probability REAL NOT NULL,
                risk_level TEXT NOT NULL,
                scanned_at TEXT NOT NULL
            )
        """)
        conn.commit()


init_db()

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
        return jsonify({
            "error": "Please enter a valid URL."
        }), 400

    url = url.strip()

    if any(char.isspace() for char in url):
        return jsonify({
            "error": "URL must not contain spaces."
        }), 400

    if not url or len(url) > 2048:
        return jsonify({
            "error": "Please enter a valid URL."
        }), 400

    if not url.startswith(("http://", "https://")):
        return jsonify({
            "error": "URL must start with http:// or https://"
        }), 400

    try:
        parsed_url = urlparse(url)

        # Reject URLs containing username or password
        if parsed_url.username is not None or parsed_url.password is not None:
            return jsonify({
                "error": "URLs containing user information are not allowed."
            }), 400

        # Reject multiple @ symbols
        if url.count("@") > 1:
            return jsonify({
                "error": "URL contains invalid characters."
            }), 400

        # Reject unsafe or invalid characters anywhere in the URL
        if re.search(r'''[<>"{}|\\^`]''', url) or re.search(r"[\x00-\x1f\x7f]", url):
            return jsonify({
                "error": "URL contains invalid characters."
            }), 400

        hostname = parsed_url.hostname

        # Validate hostname
        if not hostname:
            return jsonify({
                "error": "The URL has no valid hostname."
            }), 400

        # Validate hostname format
        if (
            not re.fullmatch(r"[A-Za-z0-9.-]+", hostname)
            or hostname.startswith(".")
            or hostname.endswith(".")
            or ".." in hostname
        ):
            return jsonify({
                "error": "URL contains an invalid hostname."
            }), 400

        # Validate port if provided
        port = parsed_url.port

        if port is not None and not (1 <= port <= 65535):
            return jsonify({
                "error": "URL contains an invalid port."
            }), 400

    except ValueError:
        return jsonify({
            "error": "Please enter a valid URL."
        }), 400

    try:
        # Predict using the raw URL model
        prediction = int(model.predict([url])[0])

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

        scanned_at = datetime.now().astimezone().isoformat(timespec="seconds")

        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                """INSERT INTO scan_history
                (url, prediction, result, phishing_probability, risk_level, scanned_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (url, prediction, result, round(phishing_score, 2), risk_level, scanned_at)
            )
            conn.commit()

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
@app.route("/api/history", methods=["GET"])
def get_history():
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """SELECT * FROM scan_history
                   ORDER BY id DESC LIMIT 100"""
            ).fetchall()

        return jsonify({"history": [dict(row) for row in rows]})

    except Exception:
        app.logger.exception("Unable to retrieve scan history")
        return jsonify({
            "error": "Unable to retrieve scan history."
        }), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
