
import os
import pandas as pd

from urllib.parse import urlparse
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR, "dataset", "legitphish_clean.csv"
)

df = pd.read_csv(DATASET_PATH)
df = df.dropna(subset=["URL", "ClassLabel"])

# Extract hostname to keep the same website in only one split
def get_hostname(url):
    try:
        if not url.startswith(("http://", "https://")):
            url = "http://" + url
        return urlparse(url).hostname or ""
    except Exception:
        return ""

df["hostname"] = df["URL"].astype(str).apply(get_hostname)

# Remove rows with missing hostname
df = df[df["hostname"] != ""]

feature_columns = [
    column for column in df.columns
    if column not in ["URL", "ClassLabel", "hostname"]
]

X = df[feature_columns]

# App convention: 0 = Legitimate, 1 = Phishing
y = (df["ClassLabel"] == 0).astype(int)

groups = df["hostname"]

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_index, test_index = next(
    splitter.split(X, y, groups=groups)
)

X_train = X.iloc[train_index]
X_test = X.iloc[test_index]
y_train = y.iloc[train_index]
y_test = y.iloc[test_index]

print("Training rows:", len(X_train))
print("Testing rows:", len(X_test))
print("Unique train domains:", groups.iloc[train_index].nunique())
print("Unique test domains:", groups.iloc[test_index].nunique())

# Confirm no domain overlap
overlap = set(groups.iloc[train_index]) & set(groups.iloc[test_index])
print("Domain overlap:", len(overlap))

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=20,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

print("\nTraining domain-split model...")
model.fit(X_train, y_train)

predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

print("\nAccuracy:", round(accuracy_score(y_test, predictions), 4))
print("ROC-AUC:", round(roc_auc_score(y_test, probabilities), 4))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["Legitimate", "Phishing"]
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))
