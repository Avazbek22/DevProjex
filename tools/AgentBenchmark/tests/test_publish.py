"""The published benchmark pages match their data. No network, no model."""
import sys
import unittest
from collections import Counter
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOL_DIR))

import publish  # noqa: E402


class PublishedResultsTests(unittest.TestCase):
    def test_pages_and_charts_match_the_data(self):
        self.assertEqual(publish.stale_files(), [])

    def test_every_side_has_one_session_per_task(self):
        data = publish.Data()
        sessions = Counter((run, side) for run, side, _ in data.sessions)
        expected = {(run, side): len(data.tasks) for run in data.runs for side in data.sides(run)}
        self.assertEqual(dict(sessions), expected)

    def test_every_judged_pair_covers_every_task(self):
        data = publish.Data()
        pairs = Counter((row['run'], row['first'], row['second']) for row in data.verdicts)
        expected = {(run, pair['first'], pair['second']): len(data.tasks)
                    for run, record in data.runs.items() for pair in record['judge']}
        self.assertEqual(dict(pairs), expected)

    def test_a_table_edited_by_hand_is_restored(self):
        page = (publish.DOCS / 'README.md').read_text(encoding='utf-8')
        edited = page.replace('| Run 1 | **8.7M**', '| Run 1 | **8.0M**', 1)
        self.assertNotEqual(edited, page)
        self.assertEqual(publish.fill_page(edited, publish.blocks(publish.Data())), page)

    def test_an_unknown_block_is_an_error(self):
        with self.assertRaises(publish.benchlib.BenchmarkError):
            publish.fill_page('<!-- generated:nothing -->\n<!-- /generated:nothing -->', {})


if __name__ == '__main__':
    unittest.main()
