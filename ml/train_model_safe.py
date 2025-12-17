import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.ensemble import RandomForestRegressor

print("Loading dataset...")
df = pd.read_csv("ml/final_dataset.csv")

X = df[["brand", "year", "mileage", "trim"]]
y = df["price"]

cat_features = ["brand", "trim"]
num_features = ["year", "mileage"]

preprocess = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_features),
        ("num", "passthrough", num_features),
    ]
)

model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

pipeline = Pipeline(
    steps=[
        ("preprocess", preprocess),
        ("model", model)
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Training model...")
pipeline.fit(X_train, y_train)

preds = pipeline.predict(X_test)
mae = mean_absolute_error(y_test, preds)
r2 = r2_score(y_test, preds)

print(f"MAE: {int(mae):,} Toman")
print(f"R2 Score: {round(r2, 3)}")

with open("ml/model_safe.pkl", "wb") as f:
    pickle.dump(pipeline, f)

print("Model saved to ml/model_safe.pkl")
