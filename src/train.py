from pathlib import Path

import joblib
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier


def fit_model(data, target, params):
    X = data.drop(columns=[target])
    y = data[target]
    model = RandomForestClassifier(
        n_estimators=params["n_estimators"],
        max_depth=params["max_depth"],
        random_state=params["random_state"],
    )
    return model.fit(X, y)


def main():
    with open("params.yaml") as f:
        params = yaml.safe_load(f)
    data = pd.read_csv("data/processed/train.csv")
    model = fit_model(data, params["prepare"]["target"], params["train"])
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/model.joblib")
    print(f"Model trained with {params['train']} and saved to models/model.joblib")


if __name__ == "__main__":
    main()
