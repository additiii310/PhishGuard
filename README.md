# PhishGuard – AI-Powered Phishing URL Detection System

## 1. Project Overview

PhishGuard is an AI-powered cybersecurity web application that detects potentially malicious and phishing URLs using Machine Learning.

The system analyzes URL patterns and classifies submitted URLs as either Legitimate or Potential Phishing. It also provides a phishing probability score and a risk assessment to help users identify suspicious websites.

## 2. Key Features

- AI-based phishing URL detection
- Machine Learning classification using raw URL text
- Phishing probability estimation
- Risk assessment: Low, Medium, and High
- URL validation and input handling
- Real-time scanning through a web interface
- Flask-based backend integration
- SQLite database for scan history
- Automatic saving of successful URL scans
- Scan history retrieval through REST API
- Scan history display on the web dashboard
- Refreshable scan history
- User-friendly cybersecurity dashboard

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Flask | Web application backend |
| Scikit-learn | Machine Learning |
| TF-IDF | URL text feature extraction |
| Logistic Regression | URL classification |
| Pandas | Dataset processing |
| Joblib | Model serialization |
| Database | SQLite |
| HTML, CSS, JavaScript | Frontend development |


## 4. Machine Learning Approach

PhishGuard uses a text-based Machine Learning pipeline.

**Model architecture:**

1. Input: Raw URL submitted by the user.
2. Feature Extraction: Character-level TF-IDF vectorization.
3. Classification: Logistic Regression.
4. Output: Legitimate or Potential Phishing.
5. Risk Assessment: Based on the predicted phishing probability.

**Model configuration:**
- TF-IDF analyzer: Character
- N-gram range: 3–5
- Maximum features: 100,000
- Sublinear TF: Enabled
- Classifier: Logistic Regression
- Class weighting: Balanced

## 5. Dataset

The project uses a cleaned URL dataset containing 100,872 records.

The dataset includes:
- URL
- URL-related characteristics
- Class labels

The original dataset labels are mapped to the following application labels:

- 0 = Legitimate
- 1 = Phishing

## 6. Model Evaluation

The model was evaluated using a hostname-based group split to keep training and testing hostnames separate.

**Evaluation results:**

| Metric | Result |
|---|---:|
| Accuracy | 99.75% |
| ROC-AUC | 1.000 |
| Testing Samples | 19,738 |
| Domain Overlap | 0 |

**Confusion Matrix:**

| | Predicted Legitimate | Predicted Phishing |
|---|---:|---:|
| Actual Legitimate | 7,422 | 21 |
| Actual Phishing | 29 | 12,266 |

These results represent performance on the available evaluation dataset and do not guarantee equivalent real-world detection accuracy.

## 7. Risk Assessment

PhishGuard assigns risk levels based on the predicted phishing probability:

- Low Risk: Below 40%
- Medium Risk: 40% to below 70%
- High Risk: 70% or above

## 8. Project Structure

```text
PhishGuard/
│
├── app.py
├── README.md
├── requirements.txt
│
├── database/
├── dataset/
│
├── model/
│   ├── phishguard_raw_url_model.pkl
│   └── train_domain_model.py
│
├── static/
│   ├── style.css
│   └── script.js
│
├── templates/
│   └── index.html
│
└── utils/
```

## 9. Installation and Execution

**Step 1: Clone the repository**

```bash
git clone https://github.com/additiii310/PhishGuard.git
cd PhishGuard
```

**Step 2: Create a virtual environment**

```bash
python3 -m venv venv
```

**Step 3: Activate the environment**

Mac/Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

**Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 5: Run the application**

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5001
```

Note: The trained model file and dataset must be available locally for the application and model training respectively.

## 10. Disclaimer

PhishGuard is an academic cybersecurity project developed for educational and research purposes. Its predictions are machine-learning-based estimates and should not be treated as a guarantee of website safety.

## 11. Author

Developed as a B.Tech Computer Science and Engineering cybersecurity project.

**Project Name:** PhishGuard  
**Category:** Artificial Intelligence and Cybersecurity

## 12. Future Scope

- Integration with real-time phishing threat intelligence feeds.
- Browser extension for automatic URL checking.
- Improved detection using larger and updated datasets.
- Deployment on a cloud platform.
- Enhanced user interface and reporting features.