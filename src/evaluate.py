import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.metrics import accuracy_score, f1_score

with open("params.yaml") as f:
    params = yaml.safe_load(f)

target = params["prepare"]["target"]

model = joblib.load("models/model.joblib")
data = pd.read_csv("data/processed/test.csv")
X = data.drop(columns=[target])
y = data[target]

predictions = model.predict(X)
metrics = {
    "accuracy": accuracy_score(y, predictions),
    "f1": f1_score(y, predictions, zero_division=0),
}

with open("reports/metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)
    f.write("\n")

for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("gallstone-classification")

git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()

with mlflow.start_run():
    mlflow.log_params(params["train"])
    mlflow.log_params(params["prepare"])
    mlflow.log_metrics(metrics)
    mlflow.set_tag("git_commit", git_commit)

    with TemporaryDirectory() as tmp:
        model_path = Path(tmp) / "model"
        mlflow.sklearn.save_model(
            model, str(model_path), serialization_format="cloudpickle"
        )
        mlflow.log_artifacts(str(model_path), artifact_path="model")
