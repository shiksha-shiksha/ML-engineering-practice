from pathlib import Path

import joblib
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier

with open("params.yaml") as f:
    params = yaml.safe_load(f)

data = pd.read_csv("data/processed/train.csv")
X = data.drop(columns=[params["prepare"]["target"]])
y = data[params["prepare"]["target"]]

model = RandomForestClassifier(
    n_estimators=params["train"]["n_estimators"],
    max_depth=params["train"]["max_depth"],
    random_state=params["train"]["random_state"],
)
model.fit(X, y)

Path("models").mkdir(exist_ok=True)
joblib.dump(model, "models/model.joblib")
print(f"Model trained with {params['train']} and saved to models/model.joblib")
