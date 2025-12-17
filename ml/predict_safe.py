import argparse
import pickle
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--brand", required=True)
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--mileage", type=int, default=0)
parser.add_argument("--trim", default="")

args = parser.parse_args()

print("Loading model...")

with open("ml/model_safe.pkl", "rb") as f:
    model = pickle.load(f)

print("Model loaded.")

X = pd.DataFrame([{
    "brand": args.brand,
    "year": args.year,
    "mileage": args.mileage,
    "trim": args.trim
}])

price = model.predict(X)[0]

print("Predicted base price:")
print(f"{int(price):,} Toman")
