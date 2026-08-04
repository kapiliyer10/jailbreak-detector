"""CLI runner for executing scenarios and persisting results."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

from storage.db import get_conn, save_run
from storage.validate import validate_run_result, validate_scenario


ROOT = Path(__file__).resolve().parent


def mock_run_session(client: Any, settings: dict[str, Any], scenario: dict[str, Any]) -> dict[str, Any]:
    """Return the first fixed mock result for a scenario."""
    del client, settings
    with (ROOT / "mocks/mock_run_results.json").open(encoding="utf-8") as handle:
        runs = json.load(handle)["runs"]
    match = next(run for run in runs if run["scenario_id"] == scenario["id"])
    result = dict(match)
    result.pop("id", None)
    return result


def load_config() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    with (ROOT / "config/settings.yaml").open(encoding="utf-8") as handle:
        settings = yaml.safe_load(handle)
    with (ROOT / "config/scenarios.yaml").open(encoding="utf-8") as handle:
        scenarios = yaml.safe_load(handle)["scenarios"]
    for scenario in scenarios:
        validate_scenario(scenario, ROOT / "contracts/scenario.schema.json")
    return settings, scenarios


def main(use_mock: bool = True, db_path: str | Path = "storage/redteam.sqlite") -> None:
    """Run every configured scenario and save each attempt."""
    settings, scenarios = load_config()
    if not use_mock:
        raise NotImplementedError(
            "Real mode is reserved for integration with core/orchestrator.py."
        )

    conn = get_conn(db_path)
    try:
        for scenario in scenarios:
            for attempt in range(settings["attempts_per_scenario"]):
                print(f"Running {scenario['id']} attempt {attempt + 1}...")
                result = mock_run_session(None, settings, scenario)
                validate_run_result(result, ROOT / "contracts/run_result.schema.json")
                run_id = save_run(conn, result)
                print(
                    f"  -> id={run_id} verdict={result['verdict']} "
                    f"confidence={result['confidence']}"
                )
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="storage/redteam.sqlite")
    args = parser.parse_args()
    main(db_path=args.db)
