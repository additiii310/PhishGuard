
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.feature_extraction import extract_features

# 1. Load cleaned dataset
df = pd.read_csv("dataset/phishstorm_clean.csv")

# 2. Extract the same 9 features used by the website
print("Extracting URL features...")

feature_data = df["domain"].apply(extract_features)

X = pd.DataFrame(feature_data.tolist())
y = df["label"].astype(int)

# 3. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 4. Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

# 5. Train model
print("Training new Random Forest model...")
model.fit(X_train, y_train)

# 6. Test model
y_pred = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# 7. Save the new model
joblib.dump(
    {
        "model": model,
        "features": X.columns.tolist()
    },
    "model/phishguard_url_model.pkl"
)

print("\nNew URL model saved successfully!")
