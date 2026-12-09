"""Test source-page generation for local and repository-prefixed course sites."""

import json
from pathlib import Path
import sys
from tempfile import mkdtemp
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_source_pages import build


class SourcePageTests(unittest.TestCase):
    """Check URL scope, source fidelity, anchors, and repeatable builds."""

    def setUp(self) -> None:
        self.site = Path(mkdtemp(prefix='source-pages-test-'))
        self.sources = self.site / 'downloads/opencode-source'
        self.sources.mkdir(parents=True)
        self.remote = 'https://github.com/anomalyco/opencode/blob/abc/'
        (self.sources / 'manifest.json').write_text(json.dumps({
            'repository': 'https://github.com/anomalyco/opencode',
            'version': 'v2.2.0', 'commit': 'abc', 'files': ['tool.ts'],
        }))
        (self.sources / 'tool.ts').write_text('first\nif (a < b) return "&"\n')

    def test_all_lessons_and_prefixes(self) -> None:
        for prefix in ('', '/AIST4020-OpenCode-Labs'):
            with self.subTest(prefix=prefix):
                for lab in ('getting-started', 'harness-components', 'harness-engineering'):
                    page = self.site / 'lessons' / lab / 'index.html'
                    page.parent.mkdir(parents=True, exist_ok=True)
                    link = f'<a data-href="untouched" href="{self.remote}tool.ts#L2">Source</a>'
                    original = (
                        link + '\n'
                        f'<script>const example = `{link}`;</script>'
                        '<a href="https://github.com/anomalyco/opencode">Repository</a>'
                        '<a href="https://opencode.ai/docs">Docs</a>'
                        '<a href="https://github.com/anomalyco/opencode/blob/other/tool.ts">Other version</a>'
                    )
                    page.write_text(original)
                build(self.site, self.sources, prefix)
                for lab in ('getting-started', 'harness-components', 'harness-engineering'):
                    content = (self.site / 'lessons' / lab / 'index.html').read_text()
                    self.assertIn(f'href="{prefix}/source/tool.ts.html#L2"', content)
                    self.assertIn('data-href="untouched"', content)
                    self.assertIn(f'<script>const example = `{link}`;</script>', content)
                    self.assertIn('href="https://opencode.ai/docs"', content)
                    self.assertIn('href="https://github.com/anomalyco/opencode"', content)
                    self.assertIn('/blob/other/tool.ts', content)
                source = (self.site / 'source/tool.ts.html').read_text()
                self.assertIn('id="L2"', source)
                self.assertIn('if (a &lt; b) return &quot;&amp;&quot;', source)
                self.assertIn(f'href="{self.remote}tool.ts"', source)
                self.assertIn('View on GitHub', source)
                self.assertIn('OpenCode v2.2.0', source)
                self.assertIn(f'href="{prefix}/"', source)
                before = page.read_text()
                build(self.site, self.sources, prefix)
                self.assertEqual(page.read_text(), before)

    def test_missing_snapshot_fails(self) -> None:
        page = self.site / 'lessons/index.html'
        page.parent.mkdir()
        page.write_text(f'<a href="{self.remote}missing.ts#L1">Missing</a>')
        with self.assertRaisesRegex(ValueError, 'missing from the manifest'):
            build(self.site, self.sources)

    def test_unquoted_link(self) -> None:
        page = self.site / 'lessons/index.html'
        page.parent.mkdir()
        page.write_text(f'<a href={self.remote}tool.ts#L1>Source</a>')
        build(self.site, self.sources)
        self.assertIn('href="/source/tool.ts.html#L1"', page.read_text())


if __name__ == '__main__':
    unittest.main()
