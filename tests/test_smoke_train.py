import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import joblib
import pandas as pd
from mlflow.exceptions import RestException

from src.smoke_train import log_registry, score, select_candidate, split_data
from src.train import fit_model

TARGET = "Gallstone Status"
PARAMS = {
    "target": TARGET,
    "feature_set": "full",
    "test_size": 0.2,
    "random_state": 42,
}


def sample():
    # Deliberately separable synthetic data, with unique rows.
    return pd.DataFrame(
        {
            "Age": range(20, 100),
            "Marker": [0] * 40 + [10] * 40,
            TARGET: [0] * 40 + [1] * 40,
        }
    )


class SmokeTrainTests(unittest.TestCase):
    def test_splits_are_disjoint_stratified_and_reproducible(self):
        data = sample()
        with_duplicates = pd.concat([data, data.iloc[:4]], ignore_index=True)
        parts = split_data(with_duplicates, PARAMS)
        self.assertEqual([len(part) for part in parts], [48, 16, 16])
        self.assertEqual(len(set().union(*(set(p.index) for p in parts))), 80)
        for part, repeated in zip(parts, split_data(with_duplicates, PARAMS)):
            self.assertEqual(part[TARGET].mean(), 0.5)
            pd.testing.assert_frame_equal(part, repeated)

    def test_rejects_single_class_dataset(self):
        data = sample().assign(**{TARGET: 0})
        with self.assertRaisesRegex(ValueError, "binary target"):
            split_data(data, PARAMS)

    def test_model_learns_and_can_be_reloaded(self):
        train, val, test = split_data(sample(), PARAMS)
        winner, candidates = select_candidate(train, val, TARGET, 42)
        self.assertEqual(winner["f1"], max(row["f1"] for row in candidates))
        model = fit_model(pd.concat([train, val]), TARGET, winner["params"])
        self.assertNotIn(TARGET, model.feature_names_in_)
        with tempfile.TemporaryDirectory() as tmp:
            model_file = Path(tmp) / "model.joblib"
            joblib.dump(model, model_file)
            loaded = joblib.load(model_file)
            self.assertEqual(score(loaded, test, TARGET), {"accuracy": 1.0, "f1": 1.0})

    def test_gitlab_registry_logs_to_its_own_version_run(self):
        client = Mock()
        client.get_registered_model.side_effect = RestException(
            {"message": "Missing model", "error_code": "RESOURCE_DOES_NOT_EXIST"}
        )
        client.get_model_version.side_effect = RestException(
            {"message": "Missing version", "error_code": "RESOURCE_DOES_NOT_EXIST"}
        )
        client.create_model_version.return_value = SimpleNamespace(run_id="version-run")
        dataset = {"sha256": "abc", "feature_set": "full", "test_rows": 64}
        version_run = log_registry(
            client, "experiment-run", {"trees": 32}, {"f1": 0.75}, dataset, "42"
        )
        self.assertEqual(version_run, "version-run")
        kwargs = client.create_model_version.call_args.kwargs
        self.assertEqual(kwargs["tags"], {"gitlab.version": "0.1.0"})
        self.assertIn("CSV SHA-256: abc", kwargs["description"])
        client.log_metric.assert_called_once_with("version-run", "f1", 0.75)
        self.assertEqual(
            [Path(call.args[1]).name for call in client.log_artifact.call_args_list],
            ["model.joblib", "metrics.json", "dataset.json"],
        )
        client.set_tag.assert_any_call("version-run", "gitlab.CI_JOB_ID", "42")

    def test_existing_registry_release_is_not_overwritten(self):
        client = Mock()
        client.get_model_version.return_value = SimpleNamespace(run_id="existing")
        client.get_run.return_value = SimpleNamespace(
            data=SimpleNamespace(tags={"hw5.source_run_id": "old-source"})
        )
        self.assertEqual(log_registry(client, "new", {}, {}, {}, "43"), "existing")
        client.create_model_version.assert_not_called()
        client.log_artifact.assert_not_called()


if __name__ == "__main__":
    unittest.main()
