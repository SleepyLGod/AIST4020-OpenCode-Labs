"""Package a root-URL Jekyll build for offline reading through localhost."""

import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from build_source_pages import build as build_source_pages
from check_site import check

ROOT = Path(__file__).resolve().parents[1]
REVIEW_ZIP = ROOT / '.local-checks/offline/opencode-labs-review.zip'
REVIEW_MARKER = b'OpenCode Labs review ZIP'


def export(site: Path, destination: Path) -> Path:
    """Copy a built site, localize pinned source links, and create a ZIP."""
    site = site.resolve()
    destination = destination.resolve()
    if not (site / 'lessons/harness-components/index.html').is_file():
        raise ValueError('Build the website, including Lab 2, first.')
    if destination.is_relative_to(site):
        raise ValueError('Export outside the built site folder.')
    lesson = (site / 'lessons/harness-components/index.html').read_text()
    if 'href="/assets/css/' not in lesson:
        raise ValueError('Build with an empty baseurl before exporting.')
    archive = destination.with_suffix('.zip')
    if destination.exists() or archive.exists():
        raise FileExistsError('Choose a new destination; existing exports are preserved.')
    shutil.copytree(site, destination)
    build_source_pages(destination, destination / "downloads/opencode-source")
    shutil.copyfile(ROOT / 'scripts/serve_site.mjs', destination / 'serve_site.mjs')
    (destination / 'Start.command').write_text(
        '#!/bin/zsh\ncd "$(dirname "$0")" || exit 1\n'
        'export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"\n'
        'if ! command -v node >/dev/null 2>&1; then\n'
        '  printf "Node.js is required to open this local website.\\n"\nexit 1\nfi\n'
        'node serve_site.mjs . 4182 --open\n'
    )
    (destination / 'Start.command').chmod(0o755)
    (destination / 'READ-ME.txt').write_text(
        'OpenCode Labs 离线审阅版\n\n'
        '这是原课程 Jekyll 网站的构建结果，不是另一套正文。\n'
        '在 Mac 上双击 Start.command，保持终端打开；结束时按 Ctrl+C。\n'
        '如果双击受系统限制，在此文件夹中运行：node serve_site.mjs . 4182\n'
        '浏览器打开：http://127.0.0.1:4182/lessons/harness-components/\n'
        '如果端口已被占用，将命令和网址中的 4182 都改成 4183。\n\n'
        '阅读无需联网；本机需已有 Node.js。无需安装 Ruby、Jekyll 或 npm 依赖。\n'
        '正文、图片、Trace Demo、安装包和引用的固定版本源码已包含。\n'
        'Lab 1 下的 Trace Demo 子页面可以直接点开；Raw 为默认视图。\n'
        '其他官方网站链接仍需联网。实际运行 OpenCode 调用模型也需要联网。\n'
    )
    with ZipFile(archive, 'x', ZIP_DEFLATED) as bundle:
        for item in sorted(destination.rglob('*')):
            if item.is_file():
                bundle.write(item, Path(destination.name) / item.relative_to(destination))
    return archive


def export_review(site: Path) -> Path:
    """Replace only the managed review ZIP after validating the new package."""
    folder = REVIEW_ZIP.parent
    if folder.resolve() != folder or REVIEW_ZIP.is_symlink():
        raise ValueError('The review path must not use symlinks.')
    if folder.is_relative_to(site.resolve()):
        raise ValueError('Export outside the built site folder.')
    if REVIEW_ZIP.exists():
        with ZipFile(REVIEW_ZIP) as previous:
            if previous.comment != REVIEW_MARKER:
                raise FileExistsError('Refusing to replace an unrelated ZIP.')

    folder.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem so the final replacement is atomic.
    with TemporaryDirectory(dir=folder) as staging:
        destination = Path(staging) / REVIEW_ZIP.stem
        archive = export(site, destination)
        if check(destination, ''):
            raise ValueError('Offline site has broken links.')
        with ZipFile(archive, 'a') as bundle:
            bundle.comment = REVIEW_MARKER
        with ZipFile(archive) as bundle:
            if bad_file := bundle.testzip():
                raise ValueError(f'Corrupt file in review ZIP: {bad_file}')
        return archive.replace(REVIEW_ZIP)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument('destination', type=Path, nargs='?')
    target.add_argument('--review', action='store_true', help='Update the current review ZIP only.')
    args = parser.parse_args()
    print(export_review(args.site) if args.review else export(args.site, args.destination))
