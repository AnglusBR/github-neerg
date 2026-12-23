import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from github_neerg.dashboard import read_snapshot, render_svg, statistics, write_dashboard


class DashboardTests(unittest.TestCase):
    def test_counts_events_not_commits_and_distinguishes_missing(self):
        snap = {"events": [{"type": "PushEvent", "size": 20}, {"type": "PushEvent"}, {"type": "IssuesEvent"}]}
        self.assertEqual(statistics(snap), ("3", "2", "0", "1", "0", "0"))
        self.assertEqual(statistics(None), ("—",) * 6)

    def test_dashboard_reads_existing_snapshots_is_deterministic_and_contains_no_event_payload(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            snap = {"period": "daily", "username": "AnglusBR", "date": "2026-12-22",
                    "events": [{"type": "PushEvent", "repo": "Sensitive-test-marker"}]}
            (data / "daily-latest.json").write_text(json.dumps(snap), encoding="utf-8")
            write_dashboard(root, "AnglusBR")
            paths = [root / "reports" / p for p in ("activity-dashboard.svg", "dashboard.md")]
            previous = [p.read_bytes() for p in paths]
            write_dashboard(root, "AnglusBR")
            self.assertEqual(previous, [p.read_bytes() for p in paths])
            ElementTree.fromstring(previous[0])
            combined = b"".join(previous).decode("utf-8")
            self.assertIn("22/12/2026", combined)
            self.assertIn("| Pushes | 1 | — |", combined)
            self.assertNotIn("Sensitive-test-marker", combined)

    def test_invalid_or_wrong_user_snapshot_is_unavailable(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data").mkdir()
            path = root / "data/daily-latest.json"
            path.write_text("{broken", encoding="utf-8")
            self.assertIsNone(read_snapshot(root, "daily", "AnglusBR"))
            path.write_text(json.dumps({"period": "daily", "date": "2026-12-22", "username": "other", "events": []}), encoding="utf-8")
            self.assertIsNone(read_snapshot(root, "daily", "AnglusBR"))
            ElementTree.fromstring(render_svg(None, None))


if __name__ == "__main__":
    unittest.main()
