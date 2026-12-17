# HW-5: CI

## Pipeline

See [README](../README.md#hw5-gitlab-ci) for local commands used in CI.

## Local run

Tests passed, on Gallstone v2, our RF model had the highest validation F1 (0.7692). After refitting, it scored **0.7812 accuracy** and **0.7500 F1** on the held-out test set.

## GitLab runs

Pending the first successful GitLab run. Evidence to add: pipeline with all three jobs, `gallstone-smoke` run linked to its CI job (parameters, metrics and model), `metrics.json` job artifact, and `gallstone-random-forest` version `0.1.0` (model, metrics and dataset description).
