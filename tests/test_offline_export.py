"""Check offline packaging without invoking models or rebuilding the site."""

import json
from pathlib import Path
import sys
from tempfile import mkdtemp
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from export_offline import export


class OfflineExportTests(unittest.TestCase):
    """Verify source links, preserved input, and non-overwriting exports."""

    def test_export_and_preservation(self) -> None:
        root = Path(mkdtemp(prefix='opencode-export-test-'))
        site = root / 'site'
        lesson = site / 'lessons/harness-engineering/index.html'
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


if __name__ == '__main__':
    unittest.main()
