import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

parser = argparse.ArgumentParser()
parser.add_argument("--n-estimators", type=int, default=100)
parser.add_argument("--max-depth", type=int, default=None)
parser.add_argument("--run-name", default="baseline")
parser.add_argument("--all-experiments", action="store_true")
args = parser.parse_args()

filepath = "data/processed/gallstone.csv"

if not Path(filepath).is_file():
    raise FileNotFoundError(f"Dataset file not found: {filepath}. Run dvc repro first")

data = pd.read_csv(filepath)
X = data.drop(columns=["Gallstone Status"])
y = data["Gallstone Status"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("gallstone-classification")

git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def train(n_estimators, max_depth, run_name):
    with mlflow.start_run(run_name=run_name):
        model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
        )

        model.fit(X_train, y_train)
        predictions = model.predict(X_test)

        metrics = {
            "accuracy": accuracy_score(y_test, predictions),
            "f1": f1_score(y_test, predictions, zero_division=0),
            "train_accuracy": model.score(X_train, y_train),
        }

        mlflow.log_params(model.get_params())
        mlflow.log_param("test_size", 0.2)
        mlflow.log_metrics(metrics)

        mlflow.set_tags(
            {
                "data_version": "data-v2",
                "git_commit": git_commit,
            }
        )

        with TemporaryDirectory() as tmp:
            model_path = Path(tmp) / "model"
            mlflow.sklearn.save_model(model, str(model_path), serialization_format="cloudpickle")
            mlflow.log_artifacts(str(model_path), artifact_path="model")

        print(f"\nRun: {run_name}")
        for name, value in metrics.items():
            print(f"{name}: {value:.4f}")

    return model, metrics


if args.all_experiments:
    train(100, None, "baseline")
    train(300, None, "more_trees")
    train(100, 5, "limited_depth")
else:
    model, metrics = train(
        args.n_estimators,
        args.max_depth,
        args.run_name,
    )
    Path("artifacts").mkdir(exist_ok=True)
    joblib.dump(model, "artifacts/model.pkl")
    with open("artifacts/metrics.json", "w") as f:
        json.dump(metrics, f, indent=4)
