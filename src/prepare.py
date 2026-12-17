from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split


def select_features(df, params):
    df = df.drop_duplicates()
    if params["feature_set"] == "basic":
        columns = ["Age", "Gender", "Height", "Weight", params["target"]]
        df = df[columns]
    return df


def main():
    with open("params.yaml") as f:
        params = yaml.safe_load(f)["prepare"]
    df = select_features(pd.read_csv("data/raw/gallstone.csv"), params)
    train, test = train_test_split(
        df, test_size=params["test_size"], random_state=params["random_state"]
    )
    output = Path("data/processed")
    output.mkdir(parents=True, exist_ok=True)
    train.to_csv(output / "train.csv", index=False)
    test.to_csv(output / "test.csv", index=False)
    print(f"Saved {len(train)} train and {len(test)} test samples to {output}")


if __name__ == "__main__":
    main()
