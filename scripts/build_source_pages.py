"""Generate pinned source pages and localize matching lesson links after Jekyll."""

from __future__ import annotations

import argparse
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


class SourceLinks(HTMLParser):
    """Collect exact anchor-tag replacements without reserializing lesson HTML."""

    def __init__(self, content: str, mapping: dict[str, str], remote_prefix: str) -> None:
        super().__init__(convert_charrefs=False)
        self.mapping = mapping
        self.remote_prefix = remote_prefix
        self.replacements: list[tuple[int, int, str]] = []
        self.line_starts = [0]
        for match in re.finditer('\n', content):
            self.line_starts.append(match.end())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != 'a':
            return
        href = dict(attrs).get('href')
        if not href:
            return
        url = urlsplit(href)
        remote = href.split('#', 1)[0]
        if remote not in self.mapping:
            if href.startswith(self.remote_prefix) and not url.query:
                raise ValueError(f'Pinned source is missing from the manifest: {href}')
            return
        local = self.mapping[remote] + (f'#{url.fragment}' if url.fragment else '')
        original = self.get_starttag_text()
        # HTMLParser identifies links; only the href value changes in the original tag.
        updated = re.sub(
            r'''(\s+href\s*=\s*)(?:"[^"]*"|'[^']*'|[^\s>]+)''',
            lambda match: f'{match[1]}"{html.escape(local, quote=True)}"',
            original, count=1, flags=re.IGNORECASE | re.DOTALL,
        )
        line, column = self.getpos()
        offset = self.line_starts[line - 1] + column
        self.replacements.append((offset, offset + len(original), updated))


def build(site: Path, sources: Path, baseurl: str = '') -> None:
    """Generate source pages and rewrite only pinned GitHub file links in lessons."""
    site, sources = site.resolve(), sources.resolve()
    baseurl = baseurl.rstrip('/')
    if baseurl and (not baseurl.startswith('/') or baseurl.startswith('//')):
        raise ValueError('baseurl must be empty or an absolute URL path.')
    manifest = json.loads((sources / 'manifest.json').read_text(encoding='utf-8'))
    prefix = f'{manifest["repository"]}/blob/{manifest["commit"]}/'
    mapping: dict[str, str] = {}
    source_dir = site / 'source'
    source_dir.mkdir(parents=True, exist_ok=True)
    for name in manifest['files']:
        path = (sources / name).resolve()
        if not path.is_relative_to(sources):
            raise ValueError(f'Source path escapes snapshot: {name}')
        source = path.read_text(encoding='utf-8')
        slug = name.replace('/', '--') + '.html'
        github_url = prefix + name
        lines = ''.join(
            f'<span id="L{i}"><a href="#L{i}">{i}</a> {html.escape(line)}</span>'
            for i, line in enumerate(source.splitlines(), 1)
        )
        (source_dir / slug).write_text(
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{html.escape(name)}</title>'
            '<style>body{margin:24px;font:16px system-ui;color:#252525;background:white}'
            'h1{font-size:18px;overflow-wrap:anywhere}p{overflow-wrap:anywhere}'
            'pre{overflow:auto;font-size:14px;line-height:1.6}'
            'pre span{display:block;min-height:1.6em}pre a{display:inline-block;width:4em;'
            'text-align:right;color:#777;text-decoration:none}span:target{background:#fff4bc}'
            '</style></head><body>'
            f'<a href="{baseurl}/">Back to course</a>'
            f'<h1>{html.escape(name)}</h1>'
            f'<p>OpenCode {html.escape(manifest["version"])} · {html.escape(manifest["commit"])}</p>'
            f'<p><a href="{html.escape(github_url, quote=True)}" target="_blank" rel="noopener">View on GitHub</a>'
            f' · <a href="{baseurl}/downloads/opencode-source/LICENSE.txt">MIT License</a></p>'
            f'<pre>{lines}</pre></body></html>', encoding='utf-8',
        )
        mapping[github_url] = f'{baseurl}/source/{slug}'
    for page in (site / 'lessons').rglob('*.html'):
        content = page.read_text(encoding='utf-8')
        parser = SourceLinks(content, mapping, prefix)
        parser.feed(content)
        for start, end, updated in reversed(parser.replacements):
            content = content[:start] + updated + content[end:]
        if parser.replacements:
            page.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    parser.add_argument('sources', type=Path)
    parser.add_argument('--baseurl', default='')
    args = parser.parse_args()
    build(args.site, args.sources, args.baseurl)
