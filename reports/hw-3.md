# HW-3: Experiment Tracking with MLflow

## Experiments

All experiments used `data-v2`  and were сonducted under the same conditions.

Three RF configurations were tested:

| Run | n_estimators | max_depth |
|---|---|---|
| baseline | 100 | None |
| more_trees | 300 | None |
| limited_depth | 100 | 5 |

## Reproducing

```bash
uv run python src/train.py --all-experiments
```

```bash
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db
```

![Output of train.py --all-experiments](images/hw-3/train-run-output.png)

### Runs

![MLflow runs](images/hw-3/runs.png)

### Parameters and metrics for chosen run

![Parameters and metrics of more_trees](images/hw-3/run-params-metrics.png)

### Model artifacts

![Model artifacts](images/hw-3/model-artifacts.png)

### Comparison

![Runs comparison](images/hw-3/comparison.png)


## Results

| Run | Accuracy | F1 | Train accuracy |
|---|---:|---:|---:|
| baseline | 0.80 | 0.79 | 1.00 |
| more_trees | **0.81** | **0.80** | 1.00 |
| limited_depth | 0.78 | 0.77 | 0.96 |

## Conclusion

Я выбрала more_trees, потому что он эта конфигурация показала лучшие результаты по нашим метрикам. НО!  Совершенно очевидно, что модели сильно переобучаются, для того, чтобы сделать хоть какой-то вывод, нужна как минимум кросс-валидация.. И что наверное еще более важно: сам набор данных невелик, поэтому разница в 1% легко может оказаться шумом — если бы мы построили доверительные интервалы, мы, вероятно, пришли бы к выводу, что существенной разницы не наблюдается.
