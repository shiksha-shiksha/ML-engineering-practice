# Gallstone Classification

This project showcases training of a simple RF model to predict gallstone disease on table data.
Dataset concists of medical measurements and binary disease outcome, which is used as a target.

## Project website

Build the site from the repository root:

```bash
quarto render docs
```

[Open the website](https://shiksha-shiksha.github.io/ML-engineering-practice/)

![Homepage](reports/images/hw-6/home.png)

## Dataset

- **Name:** Gallstone
- **Source:** Kaggle [`yasserhessein/gallstone`](https://www.kaggle.com/datasets/yasserhessein/gallstone)
- **License (Kaggle):** CC BY-NC-SA 4.0
- **Original:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/1150/gallstone-1) (CC BY 4.0). Esen et al. (2024), https://doi.org/10.1097/md.0000000000037258

## Getting started & Installation

You need python 3.11 and [uv](https://docs.astral.sh/uv/).

Clone the repository:

```bash
git clone git@github.com:shiksha-shiksha/ML-engineering-practice.git
cd ML-engineering-practice
```
Install dependencies from the lock file:

```bash
uv sync --locked
```
Download data:

```bash
uv run python -m src.get_data
```
Or download and prepare data with DVC:

```bash
uv run dvc repro
```

The dataset will be saved to `data/raw/gallstone.csv`.

## Code checks

Install pre-commit hooks:

```bash
uv run pre-commit install
```

Run all checks:

```bash
uv run pre-commit run --all-files
```

Run Ruff:

```bash
uv run ruff check .
uv run ruff format --check .
```

## Pipeline (DVC)

The DVC pipeline in `dvc.yaml` runs these stages:
`get_data => prepare => train => evaluate`.

```bash
uv run dvc repro
uv run dvc dag
uv run dvc metrics show
```

The `evaluate` stage also logs each run (params, metrics, model) to MLflow:

```bash
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db
```

## Reproducibility

To run the entire project from scratch:

```bash
uv sync --locked
uv run dvc repro
uv run pre-commit run --all-files
```

## Data versioning

The project uses DVC for data versioning and preparation.

## GitLab CI

[GitLab project](https://gitlab.com/shiksha-shiksha-group/ML-engineering-practice)

To run the checks and training locally:

```bash
uv sync --locked --python 3.12
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m src.get_data --version 2
uv run --locked python -m src.smoke_train
```
