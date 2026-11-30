from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from lesson_automation import MARKER, prepare


class LessonAutomationTests(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.index = self.root / 'index.html'
        self.index.write_text(MARKER, encoding='utf-8')
        self.materials = self.root / 'training_material'
        self.materials.mkdir()
        self.first = date(2026, 12, 1)
        self.agent = Mock(side_effect=[
            'Practice dictionaries',
            '{"title":"Dictionaries","summary":"Count words","body":"Use <example>."}',
            'APPROVED',
        ])

    def test_biweekly_draft_is_reviewed_linked_and_only_created_once(self):
        self.assertFalse(prepare(self.root, self.first, date(2026, 11, 30), self.agent))
        self.agent.assert_not_called()
        self.assertTrue(prepare(self.root, self.first, date(2026, 12, 16), self.agent))
        self.assertEqual([call.args[0] for call in self.agent.call_args_list],
                         ['planner', 'writer', 'reviewer'])
        self.assertIn('training_material/class-2026-12-15.html', self.index.read_text())
        self.assertIn('&lt;example&gt;', (self.materials / 'class-2026-12-15.html').read_text())
        self.assertFalse(prepare(self.root, self.first, date(2026, 12, 28), self.agent))
        self.assertEqual(self.agent.call_count, 3)

    def test_reviewer_rejection_leaves_site_untouched(self):
        self.agent.side_effect = [
            'Plan', '{"title":"Topic","summary":"Summary","body":"Body"}', 'Fix the example',
        ]
        with self.assertRaisesRegex(ValueError, 'Fix the example'):
            prepare(self.root, self.first, self.first, self.agent)
        self.assertEqual(self.index.read_text(), MARKER)
        self.assertEqual(list(self.materials.iterdir()), [])

    def test_leaderboard_example_runs_and_preserves_ties(self):
        from html import unescape
        from contextlib import redirect_stdout
        from io import StringIO
        import re

        lesson = Path(__file__).parent / 'training_material' / 'guessing-game-leaderboard.html'
        example = re.search(r'<pre><code>(from operator.*?)</code></pre>',
                            lesson.read_text(encoding='utf-8'), re.DOTALL)
        output = StringIO()
        with redirect_stdout(output):
            exec(unescape(example.group(1)), {})
        self.assertEqual(output.getvalue(),
                         '1. Leo: 2 guesses\n2. Ava: 2 guesses\n3. Mia: 5 guesses\n')
