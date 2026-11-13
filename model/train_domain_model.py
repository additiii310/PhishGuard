import pandas as pd
import joblib
from urllib.parse import urlparse
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score

df = pd.read_csv("dataset/legitphish_clean.csv")
df = df.dropna(subset=["URL", "ClassLabel"])
df = df.drop_duplicates(subset=["URL"])

def get_domain(url):
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    return urlparse(url).hostname or ""

df["domain"] = df["URL"].astype(str).apply(get_domain)
df = df[df["domain"] != ""]

X = df["URL"].astype(str)
y = (df["ClassLabel"] == 0).astype(int)
groups = df["domain"]

splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
train_idx, test_idx = next(splitter.split(X, y, groups))

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        analyzer="char",
        ngram_range=(3, 5),
        max_features=100000,
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ))
])

print("Training domain-based model...")
model.fit(X.iloc[train_idx], y.iloc[train_idx])

predictions = model.predict(X.iloc[test_idx])
probabilities = model.predict_proba(X.iloc[test_idx])[:, 1]

print("\nAccuracy:", round(accuracy_score(y.iloc[test_idx], predictions), 4))
print("ROC-AUC:", round(roc_auc_score(y.iloc[test_idx], probabilities), 4))
print("\nClassification Report:")
print(classification_report(y.iloc[test_idx], predictions, target_names=["Legitimate", "Phishing"]))
print("Confusion Matrix:")
print(confusion_matrix(y.iloc[test_idx], predictions))

joblib.dump({
    "model": model,
    "features": ["URL"],
    "label_mapping": {"0": "Legitimate", "1": "Phishing"}
}, "model/phishguard_raw_url_model.pkl")

print("\nNew domain-based model saved successfully!")
