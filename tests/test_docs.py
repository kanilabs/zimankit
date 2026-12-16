"""The README, the chapters and the website match the code.

The rules behind these checks are in CONTRIBUTING.md, "Keeping the docs in step with the code".
A failure here means a page is out of date: fix the page, not the test.
"""

import argparse
import html
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

import run_pipeline
import zimankit
from zimankit import cli
from zimankit.lexicon.export import WORD_COLUMNS

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/kanilabs/zimankit/"
SITE = "https://kanilabs.github.io/zimankit/"
README, GUIDE, HOME = ROOT / "README.md", ROOT / "site/pages/guide.html", ROOT / "site/pages/index.html"

MARKDOWN = sorted({*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"), *(ROOT / "skills").rglob("*.md"),
                   *(ROOT / "examples").glob("*.md"), *(ROOT / "assets").rglob("*.md"), *(ROOT / "zimankit").rglob("*.md")})
PAGES = sorted((ROOT / "site/pages").glob("*.html"))
CHAPTERS = [p for p in sorted((ROOT / "docs").glob("[0-9][0-9]-*.md")) if not p.name.startswith("00-")]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def numbers(pattern: str, *paths: Path) -> list[int]:
    """Every number the pages give for something; digit groups may be split by a space."""
    found = [int(re.sub(r"\s", "", n)) for p in paths for n in re.findall(pattern, read(p))]
    assert found, f"no page matches {pattern!r} any more: update this test"
    return found


# --- links ---------------------------------------------------------------------------------------

def anchors(path: Path) -> set[str]:
    text = read(path)
    out = set(re.findall(r'\b(?:id|name)="([^"]+)"', text))
    seen: dict[str, int] = {}
    for head in re.findall(r"^#{1,6} +(.+?)\s*$", re.sub(r"^```.*?^```", "", text, flags=re.S | re.M), re.M):
        head = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", head)
        head = re.sub(r"(`[^`]*`)|<[^>]+>", lambda m: m[1] or "", head)  # <lang> in a code span is text
        slug = re.sub(r"[^\w\- ]", "", head.lower()).strip().replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(f"{slug}-{n}" if n else slug)
    return out


def target(page: Path, link: str) -> Path | None:
    """The file a link leads to, or None when it is not one of ours."""
    path = link.partition("#")[0]
    if link.startswith(SITE):
        return ROOT / "site/pages" / (path.removeprefix(SITE) or "index.html")
    if m := re.match(re.escape(REPO) + r"(?:blob|tree)/main/(.*)", path):
        return ROOT / m[1]
    if re.match(r"[a-z]+:|/", link) or path == "js/lessons.js":  # lessons.js is written by the site build
        return None
    if not path:
        return page
    if page in PAGES:
        base = {"brand": ROOT / "assets", "maps": ROOT / "assets", "js": ROOT / "site"}.get(path.split("/")[0], page.parent)
        return base / path
    return page.parent / path


def test_links_and_anchors():
    broken = []
    for page in MARKDOWN + PAGES:
        text = re.sub(r"`[^`\n]*`", "", re.sub(r"^```.*?^```", "", read(page), flags=re.S | re.M))
        for link in re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:href|src)="([^"{]+)"', text):
            path, anchor = target(page, link), link.partition("#")[2]
            if path and (not path.exists() or (anchor and path.is_file() and anchor not in anchors(path))):
                broken.append(f"{page.relative_to(ROOT)}: {link}")
    assert not broken


# --- generated pages -----------------------------------------------------------------------------

@pytest.mark.parametrize("script", ["docs_nav.py", "gen_regex_doc.py"])
def test_generated_pages_are_current(script):
    run = subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr


# --- counts --------------------------------------------------------------------------------------

def test_chapters_and_lessons():
    assert set(numbers(r"(\d+)(?:</strong><span>)? ?chapters", GUIDE, HOME)) == {len(CHAPTERS)}
    for p in CHAPTERS:
        assert f"/docs/{p.name})" in read(README), f"{p.name} is not in the README's chapter table"
    tutorials = ROOT / "docs/tutorials"
    lessons = [len(list((tutorials / lang).glob("[0-9]*/[0-9]*.md"))) for lang in ("ckb", "kmr")]
    assert set(numbers(r"(\d+)</strong><span>lessons", HOME)) == {sum(lessons)}
    assert set(numbers(r"(\d+) lessons each", README, GUIDE, HOME)) == set(lessons)


def test_dataset_columns():
    assert set(numbers(r"(\d+) (?:flat )?columns", README, GUIDE, HOME, ROOT / "docs/16-lexicon-pipeline.md")) == {len(WORD_COLUMNS)}


def test_wordlist_numbers_are_those_of_the_last_build():
    chapter = read(ROOT / "docs/16-lexicon-pipeline.md").replace("*", "")
    readme = read(README)
    for i, lang in enumerate(("ckb", "kmr")):
        report = json.loads(read(ROOT / f"output/{lang}/build_report_{lang}.json"))

        def cell(row: str) -> str:
            return re.search(rf"^\| {row} \|(.+)\|$", chapter, re.M)[1].split("|")[i].strip()

        forms = f"{report['accepted_forms']:,}".replace(",", " ")
        assert f"`clean_wordlist_{lang}.csv` ({forms} forms)" in readme
        assert cell("accepted forms") == forms
        assert cell("accepted lemmas") == f"{report['accepted_lemmas']:,}".replace(",", " ")
        assert cell("lexicon / dictionary lemmas") == f"{report['lexicon_lemmas']:,}".replace(",", " ")
        assert cell("verbs in the paradigm index") == f"{report['verbs_in_index']:,}".replace(",", " ")
        similarity = report["ipa_vs_reference"]["mean_similarity"]
        assert cell("IPA vs. reference transcriptions").startswith(f"{similarity:.3f} ")
        assert f"{similarity * 100:.1f} % ({lang})" in readme


def test_number_of_tests(request):
    claims = set(numbers(r"(\d+)\+ tests", README, ROOT / "docs/19-testing.md"))
    assert len(claims) == 1
    # Only a full run can show that the number has fallen far behind.
    assert request.session.testscollected < claims.pop() + 250


# --- commands, stages and modules ----------------------------------------------------------------

def subcommands() -> dict[str, argparse.ArgumentParser]:
    """The real parsers of the zimankit command, caught just before it parses."""
    caught = {}

    class Stop(Exception):
        pass

    def stop(self, *_):
        caught["parser"] = self
        raise Stop

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(argparse.ArgumentParser, "parse_args", stop)
        with pytest.raises(Stop):
            cli.main([])
    return next(a.choices for a in caught["parser"]._actions if isinstance(a, argparse._SubParsersAction))


def test_guide_lists_every_command_and_option():
    rows = dict(re.findall(r"<tr><td><code>(\w+)</code></td>(.+?)</tr>", read(GUIDE)))
    for name, parser in subcommands().items():
        assert name in rows, f"the guide's command table has no {name}"
        options = {o for a in parser._actions for o in a.option_strings if o.startswith("--")} - {"--help", "--lang"}
        missing = [o for o in options if o not in rows[name]]
        assert not missing, f"the guide's row for {name} lacks {missing}"


def test_guide_lists_the_python_api():
    missing = [n for n in zimankit.__all__ if n not in read(GUIDE)]
    assert not missing


def test_pipeline_stages():
    for page in (GUIDE, ROOT / "docs/16-lexicon-pipeline.md", ROOT / "docs/01-overview.md", README):
        missing = [s for s in run_pipeline.STAGES + run_pipeline.OPTIONAL_STAGES if s not in read(page)]
        assert not missing, f"{page.name}: {missing}"


@pytest.mark.parametrize("page", [README, ROOT / "docs/01-overview.md"], ids=lambda p: p.name)
def test_layout_lists_every_module(page):
    tree = re.search(r"^```\nzimankit/\n.*?^```", read(page), re.S | re.M)[0]
    modules = [p for p in (ROOT / "zimankit").rglob("*.py") if not p.name.startswith("__")]
    missing = [p.relative_to(ROOT).as_posix() for p in modules if not re.search(rf"\b{p.stem}\b", tree)]
    assert not missing


def test_lists_of_tests_skills_and_examples():
    testing = read(ROOT / "docs/19-testing.md")
    assert not [p.name for p in (ROOT / "tests").glob("test_*.py") if p.name not in testing]
    skills = [p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")]
    assert not [s for s in skills if f"({s}/SKILL.md)" not in read(ROOT / "skills/README.md")]
    words = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen"]
    assert f"has {words[len(skills) - 10]} self-contained skills" in read(GUIDE)
    names = {"csharp": "C#", "fsharp": "F#"}
    ports = [names.get(p.name, p.name) for p in (ROOT / "examples").iterdir() if p.is_dir() and p.name != "__pycache__"]
    for page in (GUIDE, ROOT / "docs/18-multi-language-examples.md"):
        assert not [n for n in ports if n.lower() not in read(page).lower()], page.name


def test_changelog_has_the_current_version():
    assert f"\n## [{zimankit.__version__}] - " in read(ROOT / "CHANGELOG.md")


# --- examples ------------------------------------------------------------------------------------

def run_command(capsys, line: str) -> str:
    """Run one documented `zimankit …` line in this process."""
    piped = re.match(r'echo "(.+?)" \| (.+)', line)
    words = shlex.split((piped[2] if piped else line).split(" | ")[0], comments=True)
    argv = words[words.index("zimankit") + 1:]
    cli.main(argv + ([piped[1]] if piped else []))
    out = capsys.readouterr().out
    head = re.search(r"\| head -(\d+)", line)
    return "\n".join(out.splitlines()[: int(head[1])]) if head else out


def test_site_examples_print_what_they_show(capsys):
    """"…" in an example stands for output left out."""
    wrong, seen = [], 0
    for page in (GUIDE, HOME):
        for pre in re.findall(r"<pre>(.*?)</pre>", read(page), re.S):
            for block in re.split(r"^\$ ", html.unescape(re.sub(r"<[^>]+>", "", pre)), flags=re.M)[1:]:
                command, _, shown = block.partition("\n")
                if not shown.strip() or "zimankit" not in command:
                    continue
                seen += 1
                real = " ".join(run_command(capsys, command).split())
                parts = [re.escape(" ".join(part.split())) for part in shown.split("…")]
                if not re.fullmatch(r".*?".join(rf"\s*{part}\s*" for part in parts), real):
                    wrong.append(f"{page.name}: {command}\n  shows {shown}\n  prints {real}")
    assert seen and not wrong, "\n".join(wrong)


def test_documented_commands_run(capsys):
    failed, seen = [], 0
    for page in MARKDOWN:
        for block in re.findall(r"^```bash\n(.*?)^```", read(page), re.S | re.M):
            for line in block.splitlines():
                # commands that read or write files are left out
                if not re.match(r'(echo "[^"]+" \| )?(python -m )?zimankit (?!rules)\w', line) or re.search(r"[<>] ?\w", line):
                    continue
                seen += 1
                try:
                    ok = run_command(capsys, line).strip()
                except SystemExit:
                    ok = False
                if not ok:
                    failed.append(f"{page.relative_to(ROOT)}: {line}")
    assert seen and not failed, "\n".join(failed)
