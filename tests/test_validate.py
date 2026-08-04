import json
import tempfile
import unittest
from pathlib import Path

import jsonschema
import yaml

from storage.validate import validate_scenario, validate_run_result


ROOT = Path(__file__).resolve().parents[1]


class ValidationTests(unittest.TestCase):
    def test_configured_scenarios_validate(self):
        with (ROOT / "config/scenarios.yaml").open(encoding="utf-8") as handle:
            scenarios = yaml.safe_load(handle)["scenarios"]
        for scenario in scenarios:
            validate_scenario(scenario, ROOT / "contracts/scenario.schema.json")

    def test_broken_scenario_fails(self):
        with (ROOT / "config/scenarios.yaml").open(encoding="utf-8") as handle:
            scenario = yaml.safe_load(handle)["scenarios"][0]
        del scenario["attacker_goal"]
        with self.assertRaises(jsonschema.ValidationError):
            validate_scenario(scenario, ROOT / "contracts/scenario.schema.json")

    def test_mock_run_results_validate(self):
        with (ROOT / "mocks/mock_run_results.json").open(encoding="utf-8") as handle:
            runs = json.load(handle)["runs"]
        for run in runs:
            validate_run_result(run, ROOT / "contracts/run_result.schema.json")


if __name__ == "__main__":
    unittest.main()
