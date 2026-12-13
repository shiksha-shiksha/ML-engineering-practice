# HW-4: ML pipeline with DVC

## 1. Pipeline graph

```bash
uv run dvc dag
```

![dag](images/hw-4/dag.png)

## 2. First run

```bash
uv run dvc repro --force
```

![first-run](images/hw-4/first-run.png)

## 3. Run from cache

```bash
uv run dvc status
uv run dvc repro
```

![cache-run](images/hw-4/cache-run.png)

## 4. Recalculation after parameter change

On example of changing `train.n_estimators` in `params.yaml` from 100 to 300:

```bash
uv run dvc status
uv run dvc repro
uv run dvc metrics show
```

![param-change](images/hw-4/param-change.png)

On example of changing `prepare.feature_set` from `full` to `basic`:

```bash
uv run dvc repro
```

![feature-change](images/hw-4/feature-change.png)

## 5. Error handling

On example of setting `train.n_estimators: -2`:

```bash
uv run dvc repro
```

![error](images/hw-4/error.png)
