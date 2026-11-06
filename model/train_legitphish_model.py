
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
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

MODEL_PATH = os.path.join(
    BASE_DIR, "model", "phishguard_legitphish_model.pkl"
)

# Load cleaned dataset
df = pd.read_csv(DATASET_PATH)

# URL and ClassLabel are not input features
feature_columns = [
    column for column in df.columns
    if column not in ["URL", "ClassLabel"]
]

X = df[feature_columns]

# Dataset mapping:
# ClassLabel 0 = Phishing
# ClassLabel 1 = Legitimate
#
# Our app mapping:
# 0 = Legitimate
# 1 = Phishing
y = (df["ClassLabel"] == 0).astype(int)

print("Dataset shape:", df.shape)
print("\nApp label counts:")
print("Legitimate (0):", (y == 0).sum())
print("Phishing (1):", (y == 1).sum())

# Split data into train and test sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Create model
model = RandomForestClassifier(
    n_estimators=300,
    max_depth=20,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

print("\nTraining model...")
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
y_probability = model.predict_proba(X_test)[:, 1]

print("\nAccuracy:", round(accuracy_score(y_test, y_pred), 4))
print("ROC-AUC:", round(roc_auc_score(y_test, y_probability), 4))

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=["Legitimate", "Phishing"]
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Show top feature importances
importance = pd.Series(
    model.feature_importances_,
    index=feature_columns
).sort_values(ascending=False)

print("\nTop 10 Important Features:")
print(importance.head(10))

# Save model and its feature order
joblib.dump(
    {
        "model": model,
        "features": feature_columns,
        "label_mapping": {
            "0": "Legitimate",
            "1": "Phishing"
        }
    },
    MODEL_PATH
)

print("\nModel saved to:", MODEL_PATH)
