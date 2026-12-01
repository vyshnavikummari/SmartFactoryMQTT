import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# 1. Load dataset
df = pd.read_csv("factory_data.csv")

print("Dataset loaded successfully!")
print(df.head())

# 2. Select input features
features = [
    "machine_id",
    "production_rate",
    "cycle_time",
    "idle_time",
    "utilization"
]

X = df[features]

# 3. Select target
y = df["bottleneck"]

# 4. Preprocess machine ID
preprocessor = ColumnTransformer(
    transformers=[
        ("machine", OneHotEncoder(handle_unknown="ignore"), ["machine_id"])
    ],
    remainder="passthrough"
)

# 5. Create ML pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        random_state=42
    ))
])

# 6. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 7. Train model
model.fit(X_train, y_train)

print("\nModel training completed!")

# 8. Predict test data
y_pred = model.predict(X_test)

# 9. Evaluate
accuracy = accuracy_score(y_test, y_pred)

print("\nAccuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# 10. Save model
joblib.dump(model, "bottleneck_model.pkl")

print("\nModel saved as bottleneck_model.pkl")