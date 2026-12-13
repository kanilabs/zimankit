# Contributing to zimankit

## Branches (git flow)

| branch | purpose |
|---|---|
| `main` | released code only. Every commit on `main` is a tagged release (`vX.Y.Z`). The website is deployed from `main`. |
| `develop` | the integration branch. Features are merged here. |
| `feature/<name>` | one feature or fix, branched from `develop` and merged back with `--no-ff`. |
| `release/X.Y.Z` | release preparation: version bump and changelog, branched from `develop`. |
| `hotfix/X.Y.Z` | an urgent fix to a release, branched from `main`. |

```bash
git switch develop && git switch -c feature/my-change
# … commit …
python -m pytest -q
git switch develop && git merge --no-ff feature/my-change
```

## Making a release

1. `git switch -c release/X.Y.Z develop`
2. Set `__version__` in `zimankit/__init__.py`, and move the `[Unreleased]` notes in `CHANGELOG.md` under a new `[X.Y.Z] - YYYY-MM-DD` heading.
3. Check it: `python -m pytest -q && scripts/build_release.sh`. Retake the screenshots too (see [Images, screenshots and figures](#images-screenshots-and-figures)), so the README and the site show the released version.
4. Merge it into `main` with `--no-ff` and tag it there: `git tag -a vX.Y.Z -m "zimankit X.Y.Z"`
5. Merge `main` back into `develop`, delete the release branch, and push `main`, `develop` and the tag.

Pushing the tag starts [`.github/workflows/release.yml`](.github/workflows/release.yml). It runs the tests and builds the wheel, sdist, `.deb` and source archives. It then publishes the wheel and sdist to PyPI, and all the files on a GitHub release with the changelog section as its notes. The two publishing jobs are separate, so one can be re-run if the other fails. A version number can be uploaded to PyPI only once; a mistake needs a new version.

## The lexicon bundle

The full lexicon is built from private raw data, so CI cannot make it. After a release that changes the data, build it from the tagged code on a machine that has the cache and attach it by hand:

```bash
python run_pipeline.py --stages build,rules,export,bundle
gh release upload vX.Y.Z output/bundle/zimankit-lexicon-X.Y.Z.tar.zst output/bundle/zimankit-lexicon-X.Y.Z.tar.zst.sha256
```

The stage needs `zstd` and `pyarrow` (`pip install 'zimankit[kaggle]'`).

## The Kaggle dataset

The same export is published as a new version of the Kaggle dataset, after the bundle:

```bash
python scripts/publish_kaggle.py --check   # what would be uploaded; uploads nothing
python scripts/publish_kaggle.py
```

If the upload stops for any reason, run the same command again and it continues from the last byte Kaggle received. The resume state is kept in `~/.cache/zimankit/kaggle-upload`, so a reboot does not lose it. Rebuilding the export changes the files, and those upload again from the start.

## PyPI: Trusted Publishing

zimankit publishes to [PyPI](https://pypi.org/project/zimankit/) with [Trusted Publishing](https://docs.pypi.org/trusted-publishers/): PyPI trusts this repository's release workflow through OpenID Connect, so no password or API token is stored anywhere.

The connection is set up once. On PyPI, go to **Account settings → Publishing → Add a new pending publisher** and enter:

| field | value |
|---|---|
| PyPI project name | `zimankit` |
| Owner | `kanilabs` |
| Repository name | `zimankit` |
| Workflow name | `release.yml` |
| Environment name | `pypi` |

The `pypi` environment on GitHub accepts deployments only from `v*` tags. The first release turns the pending publisher into a normal one and creates the project.

Continuous integration builds the package and checks its metadata and classifiers on every push, so problems show up before a release. Links and images in `README.md` must be absolute, because PyPI shows the README without the repository; a test checks this.

## Tests and generated files

- `python -m pytest -q` runs the whole suite, including the ground-truth matrix and the tutorial drift check.
- Tutorial tables are generated: run `python scripts/gen_tutorials.py` after changing a skill.
- Brand files are generated: run `uv run python scripts/make_brand.py` after changing the logo (needs Inkscape, ImageMagick, and the Manrope and Sahel fonts).
- The website lives in [`site/`](site/). Build and preview it with `scripts/build_site.sh && python3 -m http.server -d _site 8123`.
- `uv run --no-project --with playwright python scripts/check_site.py` checks the built site in a browser at phone to desktop widths: errors, sideways scrolling, broken images, tap targets and the playground. Add `--shots assets/brand/screenshots` to retake the screenshots.
- Site colours are tokens at the top of `site/css/site.css`; a test keeps text at 4.5:1 contrast in both themes. Icons are [Lucide](https://lucide.dev) (ISC, see `site/icons/LICENSE`). Fonts are hosted in `site/fonts/` under the Open Font License: Manrope for Latin text and Sahel for the Arabic-based script, with Estedad and Vazirmatn as choices for the reader.

## Images, screenshots and figures

- **Screenshots** in `assets/brand/screenshots/` come from the real site. Retake them after any change to `site/pages/`, `site/js/` or `site/css/`, and before every release: `scripts/build_site.sh && uv run --no-project --with playwright python scripts/check_site.py --shots assets/brand/screenshots`. Commit them in the same commit as the change, and look at a couple before committing.
- **README images** use absolute `https://raw.githubusercontent.com/kanilabs/zimankit/main/...` links, because PyPI shows the README without the repository. The file must exist in the repository; a test checks this.
- **Docs and site images** use relative paths: `../assets/...` from `docs/`, and `brand/...` or `maps/...` from `site/pages/` (the site build copies `assets/brand` and `assets/maps`; add a copy step in `scripts/build_site.py` before using another folder). A test checks that every referenced image exists.
- **Figures from books and papers** go in `assets/maps/` (maps) or `assets/figures/` (other diagrams), unchanged: extract the embedded image itself (`pdfimages -j` or `-png`), never a re-drawn or cropped copy. Each file needs a row in that folder's `README.md` with its source, page, credit line and licence; a test checks that every image is listed.
- **Check the licence before adding a figure.** A figure marked as third-party, reproduced "with permission", or "based on" such a figure is not covered by the book's licence: leave it out. Show the credit wherever the figure is shown (README, docs and site).
- **NoDerivatives and NonCommercial figures** (such as CC BY-NC-ND) stay out of the PyPI package, the lexicon bundle and the Kaggle dataset; they live in the repository and on the website only, with their credit.
