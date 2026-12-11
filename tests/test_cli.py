"""The zimankit command: every subcommand runs and prints what the guide shows."""

import json

import pytest

from zimankit import __version__
from zimankit.cli import main


def run(capsys, *argv: str) -> str:
    main(list(argv))
    return capsys.readouterr().out


def test_version(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
    assert capsys.readouterr().out.strip() == f"zimankit {__version__}"


def test_tokenize_json(capsys):
    toks = json.loads(run(capsys, "tokenize", "--json", "Min pirtûk xwend."))
    assert [t["text"] for t in toks] == ["Min", "pirtûk", "xwend", "."]
    assert toks[-1] == {"text": ".", "kind": "punct", "start": 16, "end": 17}


@pytest.mark.parametrize("argv, expected", [
    (["normalize", "كوردي"], "کوردی"),
    (["ipa", "--syllables", "jinekê"], "ʒɪ.nɛ.keː"),
    (["translit", "Îro hewa xweş e"], "ئیرۆ هەوا خوەش ئە"),
    (["lid", "Îro hewa xweş e"], "kmr\t1.0\tÎro hewa xweş e"),
    (["validate", "كتێب"], "كتێب\tکتێب\tOK"),
])
def test_commands(capsys, argv, expected):
    assert run(capsys, *argv).strip() == expected


def test_conjugate_and_ergativity(capsys):
    assert run(capsys, "conjugate", "kirin").splitlines()[0] == "dikim\ttense=present,mood=indicative,person=1sg,agreement=subject"
    out = json.loads(run(capsys, "ergativity", "Min tu dîtim."))
    assert out["alignment"] == "ergative" and out["agreement_ok"] is False


def test_parse_command(capsys):
    assert run(capsys, "parse", "Ew baş e.").splitlines()[:3] == ["1\tEw\tew\tPRON\t2\tnsubj", "2\tbaş\tbaş\tADJ\t0\troot", "3\te\te\tAUX\t2\tcop"]
    out = json.loads(run(capsys, "parse", "--json", "Min tu dîtî."))
    assert out["lang"] == "kmr" and out["alignment"]["alignment"] == "ergative"


def test_person_order_option(capsys):
    assert "A.1SG+P.3PL" not in run(capsys, "analyze", "گرتمیان", "--person-order", "agent_first")
    assert "P.1SG+A.3PL" in run(capsys, "analyze", "گرتمیان", "--person-order", "agent_last")
    assert "A.3PL+P.1SG" in run(capsys, "analyze", "گرتیانم", "--person-order", "agent_last_3sg")
    out = run(capsys, "parse", "گرتیانم.", "--lang", "ckb", "--person-order", "agent_first")
    assert "گرتن" in out


def test_parse_conllu_and_split_clitics(capsys):
    out = run(capsys, "parse", "کتێبەکەم باشە.", "--split-clitics")
    assert "1-2\tکتێبەکەم" in out and "\tم\tمن\tPRON\t" in out and "\tAUX\t" in out
    assert "1-2" not in run(capsys, "parse", "کتێبەکەم باشە.", "--conllu")
    assert "1-2\tخواردم" in run(capsys, "parse", "خواردم.", "--split-clitics")
    assert "1-2" not in run(capsys, "parse", "خواردم.", "--agent-clitic", "agreement")
    assert "\texpl\t" in run(capsys, "parse", "من نانم خوارد.", "--agent-clitic", "pronoun")
