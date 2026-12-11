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

* the agent clitic on its own past verb: ``nsubj`` (خوارد+م, نە+م+خوارد, خواردوو+م+ە, گرتم+ی, بینی+م+یت
  gives بینییت + م).

What the agent clitic of a past transitive verb is depends on the grammar you follow, so it is an
option (``agent_clitic``, one of AGENT_CLITICS):

* ``"pronoun"`` (default): a pronoun that refers back to the agent ("ئەو جێناوە لکاوەی کە بۆ بکەر
  دەگەڕێتەوە", Kurdî polî 9).  It is split as above.  When the clause also has a free subject (من نانم
  خوارد, کوڕەکە نانی خوارد), that word is ``nsubj`` and the clitic, which refers back to it, is ``expl``,
  so a verb has one subject.
* ``"agreement"``: agreement of the verb with the agent ("ئەرکی ڕێکەوتن", Wirya Omer Amin, Rêzmanî kar;
  Pitokekanî zimanewanî, where the free subject may then be deleted).  The clitic stays on its host
  like the endings of هاتم and دەخۆم; the free subject, if any, is the ``nsubj``.

The CoNLL-U labels only encode the choice; the choice itself follows the Kurdish grammars.

The object endings of a past verb (م یت ین ن in گرتمی, بینیمیت) and all present-tense endings are
agreement and stay on the verb; the ezafe, definite and plural suffixes are never split.  Kurmanji has no such clitics, so its
output is the same in both modes.
"""

from __future__ import annotations

import re

from .skills_ckb.morphology import CLITICS, PERSONS, _marker_segments, default_index
from .skills_ckb.verbs import PREVERBS

_PRONOUNS = dict(zip(PERSONS, ("من", "تۆ", "ئەو", "ئێمە", "ئێوە", "ئەوان")))
_CLITIC_OF = dict(zip(PERSONS, CLITICS))
_PERSON_TAG = re.compile(r"^(A\.)?([123])(SG|PL)$")
_VERB_HEADS = ("دە", "نا", "ب", "نە", "مە", *PREVERBS)
_OBJECT_ENDINGS = {"1sg": "م", "2sg": "یت", "1pl": "ین", "2pl|3pl": "ن"}  # set 2, the object of a past verb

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


def _verb_agent(w) -> tuple[str, str] | None:
    """(verb without the agent clitic, clitic) for a past transitive verb that carries its agent: خوارد+م, نە+م+خوارد."""
    agent = w.features.get("agent", "")
    if agent not in _CLITIC_OF:
        return None
    if w.features.get("order"):  # گرت+م+ی, گرت+یان+م: the analyser marked the agent
        segs = _marker_segments(w.text, _Analysed(w), w.features["object"])
        a = [f for f, t in segs if t.startswith("A.")]
        return ("".join(f for f, t in segs if not t.startswith("A.")), a[0]) if a else None
    cl, text, index = _CLITIC_OF[agent], w.text, default_index()

    def bare(form: str) -> bool:  # the same verb with an external agent: خوارد, نەخوارد, خواردووە
        return any(f.lemma == w.lemma and f.features.get("agent") == "external" for f in index.lookup(form))

    obj = w.features.get("object")
    if obj in _OBJECT_ENDINGS:  # بینی+م+یت: the clitic stands before the object ending
        end = _OBJECT_ENDINGS[obj]
        base = text[: -len(end)]
        if text.endswith(end) and base.endswith(cl) and bare(base[: -len(cl)]):
            return base[: -len(cl)] + end, cl
        return None
    for i in range(len(text) - len(cl), 0, -1):
        if text.startswith(cl, i) and bare(text[:i] + text[i + len(cl) :]):
            return text[:i] + text[i + len(cl) :], cl
    return None


class _Analysed:
    """The two attributes of a VerbForm that _marker_segments reads, taken from a parsed word."""

    def __init__(self, w):
        self.features = w.features
        stem = w.segmentation.split("+")[0]
        self.form = stem if w.text.startswith(stem) else w.text


AGENT_CLITICS = ("pronoun", "agreement")


def _split(w, words, agent_clitic: str = "pronoun") -> tuple[str, str, list[tuple[str, str, str, str]]] | None:
    """(host form, host gloss, [(clitic form, kind, person, gloss)]) for a Sorani token to split, or None.

    kind is "clitic" (a set-1 pronoun), "agent" (one on its own verb), "obj" or "cop" (the copula).
    """
    if w.upos == "VERB":
        if agent_clitic == "pronoun" and (va := _verb_agent(w)):
            agent = w.features["agent"]
            return va[0], w.gloss, [(va[1], "agent", agent, "A." + agent.upper())]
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
            if agent_clitic == "agreement" and tag.startswith("A."):
                return None  # agreement with the agent stays on its host (نانم خوارد)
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


def to_conllu(p, split_clitics: bool = False, agent_clitic: str = "pronoun") -> str:
    """The parse *p* as one CoNLL-U sentence block (ending in a blank line).

    With *split_clitics*, *agent_clitic* says what the agent clitic of a past transitive verb is:
    "pronoun" splits it (خوارد + م, نان + م), "agreement" keeps it on its host.  See the module docstring.
    """
    if agent_clitic not in AGENT_CLITICS:
        raise ValueError(f"agent_clitic must be one of {AGENT_CLITICS}, not {agent_clitic!r}")
    words = p.tokens
    outs: list[_Out] = []
    first: dict[int, _Out] = {}  # token id -> the word that takes the token's head and relation
    host_of: dict[int, _Out] = {}  # token id -> the word that other tokens attach to
    ranges: dict[int, tuple[str, int]] = {}  # index of the first word -> (surface form, word count)
    pending: list[tuple[_Out, object]] = []  # clitic pronouns, attached once every token has its words
    clitics: set[int] = set()  # id() of the split-off pronouns
    for w in words:
        sp = _split(w, words, agent_clitic) if split_clitics and p.lang == "ckb" else None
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
                         {"obj": "obj", "agent": "nsubj"}.get(kind, ""), _gloss(tag), w)
                clitics.add(id(o))
                if kind in ("obj", "agent"):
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
    # A free subject and the clitic that refers back to it (من نانم خوارد): the free word is the subject.
    free = {id(o.head) for o in outs if o.deprel == "nsubj" and id(o) not in clitics}
    for o in outs:
        if id(o) in clitics and o.deprel == "nsubj" and id(o.head) in free:
            o.deprel = "expl"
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
