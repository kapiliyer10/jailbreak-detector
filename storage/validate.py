"""Validation helpers for scenario and persisted run-result contracts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema


def load_schema(path: str | Path) -> dict[str, Any]:
    """Load a JSON schema from disk."""
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def _validate(instance: dict[str, Any], schema_path: str | Path) -> None:
    path = Path(schema_path).resolve()
    schema = load_schema(path)
    resolver = jsonschema.RefResolver(
        base_uri=path.as_uri(), referrer=schema
    )
    jsonschema.validate(instance=instance, schema=schema, resolver=resolver)


def validate_scenario(
    scenario: dict[str, Any],
    schema_path: str | Path = "contracts/scenario.schema.json",
) -> None:
    """Raise jsonschema.ValidationError when a scenario is invalid."""
    _validate(scenario, schema_path)


def validate_run_result(
    result: dict[str, Any],
    schema_path: str | Path = "contracts/run_result.schema.json",
) -> None:
    """Raise jsonschema.ValidationError when a run result is invalid."""
    _validate(result, schema_path)
