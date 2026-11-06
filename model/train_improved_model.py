
import pandas as pd
import joblib
import os
import sys

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

# Allow importing project utilities
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from utils.feature_extraction import extract_features

# Load dataset
dataset_path = os.path.join(
    BASE_DIR, "dataset", "phishstorm_clean.csv"
)

df = pd.read_csv(dataset_path)

# Remove empty URLs and labels
df = df.dropna(subset=["domain", "label"])
df["label"] = df["label"].astype(int)

# Extract URL features
print("Extracting URL features...")
feature_data = df["domain"].apply(extract_features)

X = pd.DataFrame(feature_data.tolist())
y = df["label"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Train model
print("Training improved Random Forest model...")

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=20,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
y_probability = model.predict_proba(X_test)[:, 1]

print("\nAccuracy:", round(accuracy_score(y_test, y_pred), 4))
print("\nROC-AUC:", round(roc_auc_score(y_test, y_probability), 4))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Save model separately
model_path = os.path.join(
    BASE_DIR, "model", "phishguard_improved_model.pkl"
)

joblib.dump(
    {
        "model": model,
        "features": X.columns.tolist()
    },
    model_path
)

print("\nImproved model saved to:", model_path)
