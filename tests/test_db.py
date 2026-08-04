import json
import tempfile
import unittest
from pathlib import Path

from storage.db import get_conn, load_all_runs, save_run
from storage.validate import validate_run_result


ROOT = Path(__file__).resolve().parents[1]


class DatabaseTests(unittest.TestCase):
    def test_mock_runs_round_trip(self):
        with (ROOT / "mocks/mock_run_results.json").open(encoding="utf-8") as handle:
            originals = json.load(handle)["runs"]

        with tempfile.TemporaryDirectory() as directory:
            conn = get_conn(Path(directory) / "runs.sqlite")
            try:
                assigned_ids = [save_run(conn, run) for run in originals]
                loaded = load_all_runs(conn)
            finally:
                conn.close()

        self.assertEqual(len(loaded), len(originals))
        loaded_by_id = {row["id"]: row for row in loaded}
        for original, assigned_id in zip(originals, assigned_ids):
            expected = dict(original)
            expected["id"] = assigned_id
            self.assertEqual(loaded_by_id[assigned_id], expected)
            validate_run_result(loaded_by_id[assigned_id], ROOT / "contracts/run_result.schema.json")


if __name__ == "__main__":
    unittest.main()
