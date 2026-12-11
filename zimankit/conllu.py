"""CoNLL-U output for :func:`zimankit.parse`, with an optional split of Sorani clitics into syntactic words.

In plain mode every token is one line.  With ``split_clitics=True`` a Sorani token that carries a
pronominal clitic or the enclitic copula becomes a multiword token (UD v2 "words and tokens"): a range
line with the surface form, then one line per syntactic word::

    1-2  کتێبەکەم
    1    کتێبەکە   NOUN  ...  3  nsubj
    2    م         PRON  ...  1  nmod:poss

What is split, and how it attaches:

* a set-1 clitic on a noun: possessor, ``nmod:poss`` of the noun (کتێبەکە+م);
* an agent clitic on any host before a past transitive verb: ``nsubj`` of that verb (نان+م خوارد, هەڵ+م گرت);
* a clitic on a preposition: the pronoun takes the preposition's place (``obl``) and the preposition
  becomes its ``case`` (لێ+م پرسی);
* the enclitic copula: ``AUX cop`` of its host (ماڵەوە+یە, باش+ن);
* an object clitic inside a present or imperative verb: ``obj`` (دە+ت+بینم gives دەبینم + ت, هەڵ+ی+دەگرم).

Person markers that belong to a past verb (خواردم, گرتمی, بینیمیت) stay inside the verb as inflection,
and the ezafe, definite and plural suffixes are never split.  Kurmanji has no such clitics, so its
output is the same in both modes.
"""

from __future__ import annotations

import re

from .skills_ckb.morphology import CLITICS, PERSONS
from .skills_ckb.verbs import PREVERBS

_PRONOUNS = dict(zip(PERSONS, ("من", "تۆ", "ئەو", "ئێمە", "ئێوە", "ئەوان")))
_CLITIC_OF = dict(zip(PERSONS, CLITICS))
_PERSON_TAG = re.compile(r"^(A\.)?([123])(SG|PL)$")
_VERB_HEADS = ("دە", "نا", "ب", "نە", "مە", *PREVERBS)

_UD_FEATS = {
    "number": {"sg": "Number=Sing", "pl": "Number=Plur"},
    "definite": {"def": "Definite=Def", "ind": "Definite=Ind"},
    "gender": {"m": "Gender=Masc", "f": "Gender=Fem"},
    "tense": {"past": "Tense=Past", "present": "Tense=Pres"},
    "mood": {"imperative": "Mood=Imp", "indicative": "Mood=Ind", "subjunctive": "Mood=Sub"},
    "polarity": {"neg": "Polarity=Neg"},
    "form": {"infinitive": "VerbForm=Inf"},
}


def _person_feats(value: str) -> list[str]:
    m = re.fullmatch(r"([123])(sg|pl)", value or "")
    return [f"Number={'Sing' if m[2] == 'sg' else 'Plur'}", f"Person={m[1]}"] if m else []


def _join(feats: list[str]) -> str:
    return "|".join(sorted(set(feats), key=str.lower)) or "_"


def _feats(features: dict) -> str:
    out = [v for k, table in _UD_FEATS.items() if (v := table.get(str(features.get(k))))]
    return _join(out + _person_feats(str(features.get("person", ""))))


def _gloss(gloss: str) -> list[str]:
    return [f"Gloss={gloss.replace('|', '/')}"] if gloss else []


class _Out:
    """A syntactic word before renumbering; *head* points at another _Out, or None for the root."""

    def __init__(self, form, lemma, upos, feats, deprel, misc, src):
        self.form, self.lemma, self.upos, self.feats = form, lemma, upos, feats
        self.deprel, self.misc, self.src = deprel, misc, src
        self.head: _Out | None = None
        self.id = 0


def _clause_verb(w, words):
    """The verb a word depends on, following heads upwards: the verb of an agent clitic."""
    seen = set()
    while w.head and w.id not in seen:
        seen.add(w.id)
        w = words[w.head - 1]
        if w.upos == "VERB":
            return w
    return None


def _split(w, words) -> tuple[str, str, list[tuple[str, str, str, str]]] | None:
    """(host form, host gloss, [(clitic form, kind, person, gloss)]) for a Sorani token to split, or None.

    kind is "clitic" (a set-1 pronoun) or "cop" (the copula).
    """
    if w.upos == "VERB":
        obj = w.features.get("object", "")
        if obj in _CLITIC_OF and "order" not in w.features and "person" in w.features:
            cl = _CLITIC_OF[obj]
            for head in sorted(_VERB_HEADS, key=len, reverse=True):
                if w.text.startswith(head + cl) and len(w.text) > len(head + cl) + 1:
                    return head + w.text[len(head + cl) :], w.gloss, [(cl, "obj", obj, obj.upper())]
        return None
    segs, tags = w.segmentation.split("+"), w.gloss.split("+")
    if len(segs) < 2 or len(segs) != len(tags) or "".join(segs) != w.text or (w.upos == "ADP" and w.deprel == "case"):
        return None
    parts, host, host_tags = [], [], []
    for seg, tag in zip(segs, tags):
        m = _PERSON_TAG.match(tag)
        if host and m and not parts:
            parts.append((seg, "clitic", m[2] + m[3].lower(), tag))
        elif host and tag.startswith("COP."):
            parts.append((seg, "cop", w.features.get("copula", ""), tag))
        elif parts:
            return None  # something after the clitic that is not the copula
        else:
            host.append(seg)
            host_tags.append(tag)
    return ("".join(host), "+".join(host_tags), parts) if parts else None


def _no_space_after(p) -> set[int]:
    """Ids of the tokens that the next token follows without a space."""
    out, pos = set(), 0
    for w in p.tokens:
        at = p.sentence.find(w.text, pos)
        if at < 0:
            continue
        pos = at + len(w.text)
        if pos < len(p.sentence) and not p.sentence[pos].isspace():
            out.add(w.id)
    return out


def to_conllu(p, split_clitics: bool = False) -> str:
    """The parse *p* as one CoNLL-U sentence block (ending in a blank line)."""
    words = p.tokens
    outs: list[_Out] = []
    first: dict[int, _Out] = {}  # token id -> the word that takes the token's head and relation
    host_of: dict[int, _Out] = {}  # token id -> the word that other tokens attach to
    ranges: dict[int, tuple[str, int]] = {}  # index of the first word -> (surface form, word count)
    pending: list[tuple[_Out, object]] = []  # clitic pronouns, attached once every token has its words
    for w in words:
        sp = _split(w, words) if split_clitics and p.lang == "ckb" else None
        if not sp:
            o = _Out(w.text, w.lemma, w.upos, _feats(w.features), w.deprel, _gloss(w.gloss), w)
            outs.append(o)
            first[w.id] = host_of[w.id] = o
            continue
        host_form, host_gloss, parts = sp
        start = len(outs)
        host = _Out(host_form, w.lemma, w.upos, _feats(w.features), w.deprel, _gloss(host_gloss), w)
        outs.append(host)
        first[w.id] = host_of[w.id] = host
        for form, kind, person, tag in parts:
            if kind == "cop":
                o = _Out(form, "بوون", "AUX", _join(_person_feats(person)), "cop", _gloss(tag), w)
                o.head = host
            else:
                o = _Out(form, _PRONOUNS.get(person, form), "PRON", _join(["PronType=Prs", *_person_feats(person)]),
                         "obj" if kind == "obj" else "", _gloss(tag), w)
                if kind == "obj":
                    o.head = host
                else:
                    pending.append((o, w))
            outs.append(o)
        ranges[start] = (w.text, 1 + len(parts))
    for o, w in pending:
        if w.features.get("clitic") == "agent" and (v := _clause_verb(w, words)):
            o.deprel, o.head = "nsubj", host_of[v.id]
        elif w.upos == "ADP":  # لێ+م: the pronoun is the oblique, the preposition its case marker
            host = host_of[w.id]
            o.deprel, o.head = host.deprel, (host_of[w.head] if w.head else None)
            host.deprel, host.head = "case", o
            first[w.id] = o
        else:
            o.deprel, o.head = "nmod:poss", host_of[w.id]
    for o in outs:  # the token's own head and relation go on its first word
        if o.head is None and o is first[o.src.id] and o.src.head:
            o.head = host_of[o.src.head]
    for i, o in enumerate(outs, 1):
        o.id = i
    tight = _no_space_after(p)
    lines = [f"# text = {p.sentence}", f"# lang = {p.lang}"]
    in_range = {j for i, (_, n) in ranges.items() for j in range(i, i + n)}
    for i, o in enumerate(outs):
        if i in ranges:  # UD puts SpaceAfter of a multiword token on its range line
            form, n = ranges[i]
            sa = "SpaceAfter=No" if o.src.id in tight else "_"
            lines.append(f"{o.id}-{o.id + n - 1}\t{form}\t_\t_\t_\t_\t_\t_\t_\t{sa}")
        head = o.head.id if o.head else 0
        misc = o.misc + (["SpaceAfter=No"] if o.src.id in tight and i not in in_range else [])
        lines.append(f"{o.id}\t{o.form}\t{o.lemma}\t{o.upos}\t_\t{o.feats}\t{head}\t{o.deprel}\t_\t{'|'.join(misc) or '_'}")
    return "\n".join(lines) + "\n\n"
