# Gallstone dataset

## Data source

Source: https://www.kaggle.com/datasets/yasserhessein/gallstone

Library for downloading: KaggleHub

Format: CSV

The clinical dataset was collected from the Internal Medicine Outpatient Clinic of Ankara VM Medical Park Hospital and includes data from 319 individuals (June 2022–June 2023), 161 of whom were diagnosed with gallstone disease. It contains 38 features, including demographic, bioimpedance, and laboratory data, and was ethically approved by the Ankara City Hospital Ethics Committee (E2-23-4632). Demographic variables are age, sex, height, weight, and BMI. Bioimpedance data includes total, extracellular, and intracellular water; muscle and fat mass; protein; visceral fat area; and hepatic fat. Laboratory features are glucose, total cholesterol, HDL, LDL, triglycerides, AST, ALT, ALP, creatinine, GFR, CRP, hemoglobin, and vitamin D. The dataset is complete, with no missing values, and balanced in terms of disease status, eliminating the need for additional preprocessing. It provides a strong foundation for machine learning-based gallstone prediction using non-imaging features.

## Target Variable

Gallstone Status — binary target variable representing gallstone disease status.

## Task

Binary classification.

## Dataset Structure

Feature group    Description

Demographic features    Age, gender

Anthropometric features    Height, weight, BMI

Medical history    Associated medical conditions

Body composition    Fat mass, muscle mass, body water

Laboratory measurements    Blood test results and biochemical indicators


## Dataset Versions

data-v1 -- consists of basic feature set, which includes only basic patient characteristics
data-v2 -- consists of full feature set

## Data storage

- Raw data: data/raw/gallstone.csv

- Prepared data: data/processed/gallstone.csv

Both files are tracked by DVC rather than Git.

## Reproduction

Download and prepare the dataset:

```
uv sync --locked
uv run dvc repro
```

```
Restore a specific dataset version from the configured DVC remote:

git checkout data-v1
uv run dvc pull
```
