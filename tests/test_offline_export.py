"""Check offline packaging without invoking models or rebuilding the site."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from export_offline import export, export_review


class OfflineExportTests(unittest.TestCase):
    """Verify source links, preserved input, and non-overwriting exports."""

    def setUp(self) -> None:
        temp = TemporaryDirectory(prefix='opencode-export-test-')
        self.addCleanup(temp.cleanup)
        root = self.root = Path(temp.name).resolve()
        site = root / 'site'
        (site / 'assets/css').mkdir(parents=True)
        (site / 'assets/css/theme.css').write_text('')
        (site / 'index.html').write_text('Home')
        lesson = site / 'lessons/harness-components/index.html'
        lesson.parent.mkdir(parents=True)
        original = '<link href="/assets/css/theme.css"><a href="https://github.com/anomalyco/opencode/blob/abc/tool.ts#L2">Source</a>'
        lesson.write_text(original)
        sources = site / 'downloads/opencode-source'
        sources.mkdir(parents=True)
        (sources / 'manifest.json').write_text(json.dumps({
            'repository': 'https://github.com/anomalyco/opencode',
            'version': 'v2.2.0', 'commit': 'abc', 'files': ['tool.ts'],
        }))
        (sources / 'tool.ts').write_text('first line\nif (a < b) return\n')
        (sources / 'LICENSE.txt').write_text('MIT')
        self.review = root / 'offline/opencode-labs-review.zip'
        review_path = patch('export_offline.REVIEW_ZIP', self.review)
        review_path.start()
        self.addCleanup(review_path.stop)

    def test_export_and_preservation(self) -> None:
        root = self.root
        site = root / 'site'
        lesson = site / 'lessons/harness-components/index.html'
        original = lesson.read_text()
        destination = root / 'review'
        archive = export(site, destination)
        self.assertEqual(lesson.read_text(), original)
        self.assertIn('/source/tool.ts.html#L2', (destination / lesson.relative_to(site)).read_text())
        source_html = (destination / 'source/tool.ts.html').read_text()
        self.assertIn('id="L2"', source_html)
        self.assertIn('a &lt; b', source_html)
        self.assertIn('href="https://github.com/anomalyco/opencode/blob/abc/tool.ts"', source_html)
        self.assertIn('View on GitHub', source_html)
        self.assertTrue((destination / 'Start.command').stat().st_mode & 0o111)
        with ZipFile(archive) as bundle:
            self.assertIsNone(bundle.testzip())
            self.assertIn('review/serve_site.mjs', bundle.namelist())
        with self.assertRaises(FileExistsError):
            export(site, destination)
        with self.assertRaises(ValueError):
            export(site, site / 'nested')
        lesson.write_text(original.replace('/assets/css/', '/prefix/assets/css/'))
        with self.assertRaises(ValueError):
            export(site, root / 'prefix-export')

    def test_review_replaces_only_the_zip(self) -> None:
        site = self.root / 'site'
        self.assertEqual(export_review(site), self.review)
        (site / 'index.html').write_text('Updated')
        export_review(site)
        self.assertEqual(list(self.review.parent.iterdir()), [self.review])
        with ZipFile(self.review) as bundle:
            self.assertEqual(bundle.read('opencode-labs-review/index.html'), b'Updated')

    def test_failed_review_preserves_previous_zip(self) -> None:
        site = self.root / 'site'
        previous = export_review(site).read_bytes()
        (site / 'index.html').write_text('<a href="/missing">Broken</a>')
        with self.assertRaisesRegex(ValueError, 'broken links'):
            export_review(site)
        self.assertEqual(self.review.read_bytes(), previous)
        self.assertEqual(list(self.review.parent.iterdir()), [self.review])

    def test_review_preserves_unrelated_zip(self) -> None:
        self.review.parent.mkdir()
        with ZipFile(self.review, 'x') as bundle:
            bundle.writestr('notes.txt', 'Keep')
        previous = self.review.read_bytes()
        with self.assertRaises(FileExistsError):
            export_review(self.root / 'site')
        self.assertEqual(self.review.read_bytes(), previous)


if __name__ == '__main__':
    unittest.main()
