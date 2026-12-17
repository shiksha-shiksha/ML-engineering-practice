import hashlib
import json
import os
from pathlib import Path

import joblib
import mlflow
import pandas as pd
import yaml
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from src.prepare import select_features
from src.train import fit_model

EXPERIMENT = "gallstone-smoke"
MODEL = "gallstone-random-forest"
VERSION = "0.1.0"
DATASET_URL = "https://www.kaggle.com/datasets/yasserhessein/gallstone"
OUTPUT = Path("artifacts/hw5")
CANDIDATES = [
    {"n_estimators": 16, "max_depth": 3},
    {"n_estimators": 32, "max_depth": 5},
    {"n_estimators": 32, "max_depth": None},
]


def split_data(raw, params):
    target = params["target"]
    if target not in raw or raw.isna().any().any() or set(raw[target]) != {0, 1}:
        raise ValueError("Expected complete Gallstone data with a binary target.")
    # Drop identical rows after selecting features as well (basic can collapse rows).
    data = select_features(raw, params).drop_duplicates()
    seed = params["random_state"]
    train_val, test = train_test_split(
        data,
        test_size=params["test_size"],
        random_state=seed,
        stratify=data[target],
    )
    train, val = train_test_split(
        train_val, test_size=0.25, random_state=seed, stratify=train_val[target]
    )
    return train, val, test


def score(model, data, target):
    predictions = model.predict(data.drop(columns=[target]))
    return {
        "accuracy": float(accuracy_score(data[target], predictions)),
        "f1": float(f1_score(data[target], predictions, zero_division=0)),
    }


def select_candidate(train, val, target, seed):
    results = []
    for candidate in CANDIDATES:
        params = {**candidate, "random_state": seed}
        model = fit_model(train, target, params)
        results.append({"params": params, **score(model, val, target)})
    # Select without looking at the held-out test set.
    best = max(results, key=lambda row: (row["f1"], row["accuracy"]))
    return best, results


def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def configure_tracking():
    uri = os.getenv("MLFLOW_TRACKING_URI")
    token = os.getenv("MLFLOW_TRACKING_TOKEN")
    gitlab_ci = os.getenv("GITLAB_CI") == "true"
    if gitlab_ci:
        expected = (
            f"{os.environ['CI_API_V4_URL']}/projects/"
            f"{os.environ['CI_PROJECT_ID']}/ml/mlflow"
        )
        if not uri or not token:
            raise RuntimeError("Set MLFLOW_TRACKING_URI and MLFLOW_TRACKING_TOKEN.")
        if uri.rstrip("/") != expected:
            raise RuntimeError("MLFLOW_TRACKING_URI must point to this GitLab project.")
    elif not uri:
        mlflow.set_tracking_uri(
            f"sqlite:///{(OUTPUT / 'mlflow.db').resolve().as_posix()}"
        )
    return gitlab_ci


def log_registry(client, run_id, params, metrics, dataset, job_id):
    try:
        client.get_registered_model(MODEL)
    except MlflowException as exc:
        if exc.error_code != "RESOURCE_DOES_NOT_EXIST":
            raise
        client.create_registered_model(MODEL, description="Gallstone Random Forest")
    try:
        version = client.get_model_version(MODEL, VERSION)
    except MlflowException as exc:
        if exc.error_code != "RESOURCE_DOES_NOT_EXIST":
            raise
    else:
        origin = client.get_run(version.run_id).data.tags.get("hw5.source_run_id")
        if not origin:
            raise RuntimeError(
                f"{MODEL} {VERSION} exists without a completed HW5 release. "
                "Inspect it in GitLab before retrying."
            )
        print(f"Keeping existing {MODEL} {VERSION} from run {origin}")
        return version.run_id

    description = (
        f"Gallstone dataset: {DATASET_URL}. "
        f"Feature set: {dataset['feature_set']}. "
        f"Binary target: Gallstone Status. CSV SHA-256: {dataset['sha256']}. "
        f"Selected by validation F1; test: {dataset['test_rows']} rows. "
        f"Source experiment run: {run_id}."
    )
    version = client.create_model_version(
        MODEL, source="", description=description, tags={"gitlab.version": VERSION}
    )
    # GitLab makes a separate run for each version; run_id/source are not copied.
    version_run_id = version.run_id
    for key, value in params.items():
        client.log_param(version_run_id, key, value)
    for key, value in metrics.items():
        client.log_metric(version_run_id, key, value)
    client.set_tag(version_run_id, "gitlab.CI_JOB_ID", job_id)
    for name in ("model.joblib", "metrics.json", "dataset.json"):
        client.log_artifact(version_run_id, str(OUTPUT / name), artifact_path="")
    client.set_tag(version_run_id, "hw5.source_run_id", run_id)
    return version_run_id


def write_evidence(run_id, experiment_id, metrics, version_run_id):
    project = os.environ["CI_PROJECT_URL"]
    pipeline = os.environ["CI_PIPELINE_URL"]
    job = os.environ["CI_JOB_URL"]
    release = f"[{MODEL} {VERSION}]({project}/-/ml/models)"
    artifact = f"{job}/artifacts/file/artifacts/hw5/metrics.json"
    lines = [
        "# HW-5: GitLab CI evidence",
        "",
        f"- [Pipeline]({pipeline})",
        f"- [Smoke job]({job})",
        f"- [Model experiments]({project}/-/ml/experiments): {EXPERIMENT}",
        f"- Experiment ID: `{experiment_id}`; run ID: `{run_id}`",
        f"- [CI artifact: metrics.json]({artifact})",
        f"- Test accuracy: {metrics['accuracy']:.4f}; test F1: {metrics['f1']:.4f}",
        f"- Model registry: {release}; version run ID: `{version_run_id}`",
        "",
    ]
    (OUTPUT / "evidence.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    gitlab_ci = configure_tracking()
    with open("params.yaml") as f:
        params = yaml.safe_load(f)

    path = Path("data/raw/gallstone.csv")
    raw = pd.read_csv(path)
    prepare = params["prepare"]
    target = prepare["target"]
    train, val, test = split_data(raw, prepare)
    winner, candidates = select_candidate(train, val, target, prepare["random_state"])
    model = fit_model(pd.concat([train, val]), target, winner["params"])
    metrics = score(model, test, target)
    logged_metrics = {**metrics, "validation_f1": winner["f1"]}
    metadata = {
        "name": "Gallstone",
        "source": DATASET_URL,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "raw_rows": len(raw),
        "train_rows": len(train),
        "validation_rows": len(val),
        "test_rows": len(test),
        "target": target,
        "feature_set": prepare["feature_set"],
        "features": model.n_features_in_,
    }
    logged_params = {
        **winner["params"],
        **prepare,
        "selection_metric": "validation_f1",
    }
    joblib.dump(model, OUTPUT / "model.joblib")
    write_json(OUTPUT / "dataset.json", metadata)
    write_json(
        OUTPUT / "metrics.json",
        {
            **logged_metrics,
            "selected_params": winner["params"],
            "candidates": candidates,
            "test_rows": len(test),
        },
    )

    experiment = mlflow.set_experiment(EXPERIMENT)
    job_id = os.getenv("CI_JOB_ID")
    run_name = f"smoke-{job_id}" if gitlab_ci else "smoke-local"
    with mlflow.start_run(run_name=run_name) as run:
        if gitlab_ci:
            mlflow.set_tags(
                {"gitlab.CI_JOB_ID": job_id, "git_commit": os.environ["CI_COMMIT_SHA"]}
            )
        mlflow.log_params(logged_params)
        mlflow.log_metrics(logged_metrics)
        for name in ("model.joblib", "metrics.json", "dataset.json"):
            mlflow.log_artifact(str(OUTPUT / name))
    if gitlab_ci:
        version_run_id = log_registry(
            MlflowClient(),
            run.info.run_id,
            logged_params,
            logged_metrics,
            metadata,
            job_id,
        )
        write_evidence(
            run.info.run_id, experiment.experiment_id, metrics, version_run_id
        )
    print(f"Test accuracy: {metrics['accuracy']:.4f}; F1: {metrics['f1']:.4f}")
    print(f"Experiment run: {run.info.run_id}; metrics: {OUTPUT / 'metrics.json'}")


if __name__ == "__main__":
    main()
