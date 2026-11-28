from pathlib import Path

import pandas as pd
import yaml

with open("params.yaml") as f:
    params = yaml.safe_load(f)["prepare"]
df = pd.read_csv("data/raw/gallstone.csv")
df = df.drop_duplicates()

if params["feature_set"] == "basic":
    columns = ["Age", "Gender", "Height", "Weight", "Gallstone Status"]
    df = df[columns]

output = Path("data/processed/gallstone.csv")
output.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output, index=False)
