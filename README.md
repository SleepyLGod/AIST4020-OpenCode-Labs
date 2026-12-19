# AIST4020 OpenCode Labs

English, student-facing labs using OpenCode to build a PDF processing tool.
Lab 1 introduces the workflow. Lab 2 explains the harness through the same
task's trace, terminal screenshots, and fixed-version source code.

## Preview locally

Maintainers need Ruby 3.3+, Bundler, and Python 3.10+. Students do not need these
website-building tools.

```sh
bundle install
bundle exec jekyll serve --host 127.0.0.1 --port 4183
```

Open <http://127.0.0.1:4183/> for the lessons. The trace dashboard used while
running OpenCode is separate from this course website.

## Lab 2 and offline review

Lab 2's introduction and contents live in `lessons/02-harness-components.md`,
with six numbered component pages (`lessons/02-components-*.md`). The earlier
walkthrough (`lessons/02-harness-engineering.md`) is retained off-navigation.
The unnumbered Trace Demo child page under Lab 1 embeds
`downloads/lab1-trace-demo.html`.
Images are in `assets/lab-02/` and `assets/lab-02-components/`; imported Page provenance is in `teacher/`.
The tracer guide is `downloads/opencode-tracer-usage.md`, a Markdown copy of
the installer's README linked from Preparation, not a lesson or demo subpage.

Alternatively, build once and serve the same preview with Node.js:

```sh
bundle exec jekyll build --baseurl ""
node scripts/serve_site.mjs _site 4183
```

Only when an offline review is requested, run this after building `_site/`:

```sh
python3 scripts/export_offline.py _site --review
```

This updates `.local-checks/offline/opencode-labs-review.zip` after checking
the links and ZIP integrity. For a separate folder and ZIP, pass an unused
destination path instead of `--review`.

Unzip the package and open `Start.command` on macOS, or run
`node serve_site.mjs . 4182` in the extracted folder. Reading needs no Ruby,
Jekyll, npm install, or internet connection. Lab 2's pinned source links
point to bundled source files; external reference websites still need a
connection. Running OpenCode against a model is separate from offline reading.

## Source pages

`downloads/opencode-source/` contains the referenced source files in their
upstream directory structure, plus the upstream MIT license. `manifest.json`
pins their repository, version, commit, and file list.

Every Jekyll build (including `jekyll serve`) runs `_plugins/source_pages.rb`,
which calls `scripts/build_source_pages.py`. It generates `/source/` pages and
rewrites matching fixed-commit file links across the lessons, preserving line
anchors. Installation, repository, and documentation links remain unchanged.
Each source page includes its version, commit, and **View on GitHub** link.
Generated HTML is build output only; do not commit it.

The same generator is used by the offline exporter. It supports both local
root URLs and the GitHub Pages repository prefix. Set `SOURCE_PAGES_PYTHON` if
the required Python interpreter is not available as `python3`.

When updating the snapshot, replace files with the exact upstream contents,
update the manifest and lesson links together, and check line anchors again.

## Check locally

```sh
python3 -m unittest discover -s tests -v
bundle exec jekyll build
python3 scripts/check_site.py _site
bundle exec jekyll build --baseurl /AIST4020-OpenCode-Labs --destination _site-prefix
python3 scripts/check_site.py _site-prefix --baseurl /AIST4020-OpenCode-Labs
```

`scripts/starter-files.txt` is the explicit download manifest. Regenerate the ZIP
after changing the starter; do not add dependency directories or run outputs.

## Publish with GitHub Pages

The site uses the [Just the Docs template](https://github.com/just-the-docs/just-the-docs-template).
Site links use Jekyll's `relative_url`; `baseurl` is empty for local preview.
In the repository's **Settings > Pages**, choose **GitHub Actions** as the source.
The **Deploy course website** workflow tests the starter, creates its ZIP,
builds the site, checks links, and deploys it. Run it from the Actions tab or push
to `main`.

The workflow reads the Pages URL and repository prefix from GitHub, rather than
hard-coding an account. After forking, enable Actions and select the same Pages
source, then run the workflow in your fork.

Local teacher records are not tracked. Jekyll excludes the starter source and
maintainer scripts from the website; students download the explicitly packaged
ZIP. Screenshot provenance is recorded in [assets/lab-01/SOURCES.md](assets/lab-01/SOURCES.md).
Historical screenshots are not a new end-to-end test of the current prompts.
