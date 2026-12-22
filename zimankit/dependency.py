"""Sentence structure: a rule-based dependency analysis for Sorani and Kurmanji.

``parse(sentence)`` returns every token with its morphological analysis, its head
(the word it depends on) and its relation to that head, using Universal
Dependencies labels (``nsubj``, ``obj``, ``obl``, ``case``, ``amod`` …), and a
plain-language explanation of each relation.

The analysis is a set of rules over zimankit's morphology, not a trained parser.
It handles simple clauses well: the verb is the root; core arguments are found by
case (Kurmanji) or by order (Sorani); adpositions attach to the noun they mark;
ezafe joins a noun to the modifier that follows it. Complex sentences get an
approximate structure, and ``notes`` says where the rules were unsure.

    >>> [ (t.text, t.deprel, t.head) for t in parse("Min pirtûk xwend.").tokens ]
    [('Min', 'nsubj', 3), ('pirtûk', 'obj', 3), ('xwend', 'root', 0), ('.', 'punct', 3)]
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from .shared_utils.schema import Analysis
from .shared_utils.tokenizer import tokenize
from .skills_ckb.verbs import PREVERBS, SET2

NOMINAL = {"NOUN", "PROPN", "PRON", "ADJ", "NUM"}
DERIVATION = {"PLACE", "ABST", "ABST|ADJZ", "ADJZ", "POSSR", "AGENT", "DIM", "NISBA", "ADVZ"}

# relation: (English name, what it means) ; Kurdish names only where the term is standard
RELATIONS = {
    "root": ("main verb", "the head of the sentence: every other word depends on it, directly or through other words"),
    "nsubj": ("subject", "who or what does the action, or is described"),
    "obj": ("object", "what the action is done to"),
    "obl": ("oblique", "a place, time, instrument, goal or other circumstance of the action"),
    "case": ("adposition", "a preposition or postposition that marks the role of its noun"),
    "amod": ("adjective modifier", "an adjective that describes the noun before it, joined by ezafe"),
    "nmod": ("noun modifier", "a word joined to the noun before it by ezafe: an attribute or a possessor"),
    "nmod:poss": ("possessor", "the owner of the noun before it, joined by ezafe"),
    "det": ("determiner", "a demonstrative or similar word that points out the noun"),
    "nummod": ("number", "a number that counts the noun"),
    "advmod": ("adverb", "a word that modifies the action: how, when, where or how much"),
    "aux": ("auxiliary", "a helping verb"),
    "cc": ("conjunction", "a word that links two parts (and, or, but)"),
    "conj": ("conjunct", "a word linked by a conjunction to an earlier word of the same kind"),
    "mark": ("subordinator", "a word that introduces a subordinate clause"),
    "cop": ("copula", "the verb “to be” linking the subject to the predicate"),
    "punct": ("punctuation", "punctuation, attached to the root"),
    "nsubj:pass": ("passive subject", "what the passive verb is about: it takes the place of the doer"),
    "advcl": ("adverbial clause", "a clause of time, reason or condition"),
    "ccomp": ("object clause", "a clause that says what was said, known or decided"),
    "acl:relcl": ("relative clause", "a clause that describes the noun before it"),
    "compound:prt": ("verb part", "the first part of a verb written as separate words, such as a preverb"),
    "compound:lvc": ("compound verb part", "the noun of a compound verb with a light verb, such as کار in کار کردن"),
    "dep": ("other", "a word whose relation the rules could not classify; attached to the verb"),
}
# Kurdish names for the relations and the word classes: (Kurmanji, Sorani).  Only terms found in a grammar,
# the glossary (docs/20-glossary.md) or the Kurmanji Wiktionary headings; "" where none was found.
RELATION_TERMS = {
    "nsubj": ("kirde", "بکەر"), "obj": ("bireser", "بەرکار"), "case": ("daçek", "ئامرازی پەیوەندی"),
    "nsubj:pass": ("", "جێگری بکەر"), "compound:lvc": ("", "کاری لێکدراو"), "cop": ("", "کاری ناتەواو"),
    "amod": ("", "دیارخەر"), "nmod": ("", "دیارخەر"), "nmod:poss": ("", "دیارخەر"),
    "cc": ("girêdek", "ئامرازی لێکدەر"), "mark": ("", "ئامرازی گەیەنەر"), "compound:prt": ("pêşlêker", "پێشگر"),
    "advcl": ("", "ڕستەی شوێنکەوتوو"), "ccomp": ("", "ڕستەی شوێنکەوتوو"), "acl:relcl": ("", "ڕستەی شوێنکەوتوو"),
}
POS_TERMS = {
    "NOUN": ("navdêr", "ناو"), "PROPN": ("serenav", "ناو"), "ADJ": ("rengdêr", "ئاوەڵناو"), "PRON": ("cînav", "جێناو"),
    "ADV": ("hoker", "ئاوەڵکار"), "VERB": ("lêker", "کردار"), "NUM": ("hejmar", "ژمارە"),
    "ADP": ("daçek", "ئامرازی پەیوەندی"), "CCONJ": ("girêdek", "ئامرازی لێکدەر"), "SCONJ": ("", "ئامرازی گەیەنەر"),
    "INTJ": ("baneşan", ""),
}
POS_NAMES = {
    "NOUN": "noun", "PROPN": "proper noun", "PRON": "pronoun", "ADJ": "adjective", "VERB": "verb", "AUX": "auxiliary",
    "ADV": "adverb", "ADP": "adposition", "DET": "determiner", "NUM": "number", "CCONJ": "conjunction",
    "SCONJ": "subordinator", "PART": "particle", "INTJ": "interjection", "PUNCT": "punctuation", "X": "other",
}
FEATURE_NAMES = {
    "case": {"dir": "direct case", "obl": "oblique case"}, "number": {"sg": "singular", "pl": "plural"},
    "definite": {"def": "definite", "ind": "indefinite"}, "gender": {"m": "masculine", "f": "feminine"},
    "tense": {"past": "past", "present": "present", "present_perfect": "present perfect", "past_perfect": "past perfect"},
}


@dataclass
class Word:
    id: int  # 1-based position
    text: str
    lemma: str
    upos: str
    segmentation: str
    gloss: str
    features: dict[str, str]
    head: int = 0  # 0 = root
    deprel: str = "dep"
    relation: str = ""  # English name of deprel
    meaning: str = ""  # what the relation means
    pos_name: str = ""  # English name of upos
    position: str = ""  # where the word stands, relative to its head
    detail: str = ""  # what the word's form says
    explanation: str = ""  # relation, meaning, position and detail as one text
    kurdish: str = ""  # standard Kurdish grammar term for the role or word class, in the sentence's language
    relation_terms: dict[str, str] = field(default_factory=dict)  # the relation named in en, kmr and ckb
    pos_terms: dict[str, str] = field(default_factory=dict)  # the word class named in en, kmr and ckb


@dataclass
class Parse:
    sentence: str
    lang: str
    tokens: list[Word]
    order: str = ""  # e.g. "subject object verb"
    alignment: dict | None = None  # Kurmanji: the split-ergativity record
    notes: list[str] = field(default_factory=list)
    issues: list[dict] = field(default_factory=list)  # Kurmanji: possible mistakes, each with a suggested fix
    correction: str = ""  # the sentence with every issue's suggested fix applied, when there are issues

    def to_dict(self) -> dict:
        return asdict(self)

    def to_conllu(self, split_clitics: bool = False, agent_clitic: str = "pronoun") -> str:
        """The parse as CoNLL-U.  *split_clitics* (Sorani): a clitic pronoun or the enclitic copula becomes
        its own syntactic word in a multiword token (کتێبەکە + م, ماڵەوە + یە, خوارد + م).  *agent_clitic*
        is the grammar's view of a past verb's agent clitic: "pronoun" (split; "expl" when a free subject
        is present) or "agreement" (kept on its host).  See zimankit/conllu.py."""
        from .conllu import to_conllu

        return to_conllu(self, split_clitics, agent_clitic)


def _analyzer(lang: str, person_order: str = "both"):
    if lang == "ckb":
        from .skills_ckb.morphology import CkbAnalyzer

        return CkbAnalyzer(person_order=person_order)
    from .skills_kmr.morphology import KmrAnalyzer

    return KmrAnalyzer()


_ANALYZERS: dict = {}


def _choose(cands: list[Analysis], nxt: list[Analysis] | None, after_prep: bool, lang: str) -> Analysis:
    """Pick the reading that fits the context: ezafe before a modifier, oblique after a preposition."""
    best = cands[0]
    nxt_pos = {a.pos for a in nxt} if nxt else set()
    if best.pos in ("VERB", "ADP", "PRON", "DET", "CCONJ", "SCONJ", "AUX", "ADV", "NUM", "PART"):
        return best
    def simplest(fits) -> Analysis | None:  # dibistan+ê, not dib+istan+ê; then the analyser's own ranking
        def rank(a: Analysis) -> tuple:
            return sum(t in DERIVATION for _, t in a.segments), -a.score

        return min((a for a in cands if fits(a)), key=rank, default=None)

    found = None
    if lang == "kmr":
        if after_prep:
            found = simplest(lambda a: a.features.get("case") == "obl")
        if not found and nxt_pos & NOMINAL:
            found = simplest(lambda a: a.features.get("ezafe"))
    else:
        if after_prep:  # بە شەقامدا: the frame's second half
            found = simplest(lambda a: a.features.get("postposition"))
        if not found and nxt_pos & NOMINAL and nxt[0].pos != "VERB":  # قوتابی هات: هات is a verb, not a modifier
            found = simplest(lambda a: "ezafe" in a.features.get("enclitic", ""))
        if not found and not nxt:  # ناردنی. at the end: no noun follows for the ezafe, so the verb نارد+ن+ی
            found = next((a for a in cands if a.pos == "VERB" and a.features.get("object") == "2pl|3pl"
                          and a.features.get("order") == "agent_last"), None)
    return found or best


_SUBJECT_ENDINGS = {"من": "م", "تۆ": "یت", "ئێمە": "ین", "ئێوە": "ن", "ئەوان": "ن"}
_PERSON = {"م": "1sg", "یت": "2sg", "ین": "1pl", "ن": "2pl|3pl"}
_DEFINITE_ENDINGS = re.compile("(ەکە|ەکان|ێک)(م|ت|ی|مان|تان|یان)?$")


def _vowel_letters(word: str) -> int:
    return sum(c in "اەۆێوی" for c in word)


def _definite_ezafe(words: list[Word], i: int) -> bool:
    """پیاوە باشەکە: ە links noun and adjective, and the definite ending goes on the adjective.

    A long noun in a vowel drops the ە (دەرگا گەورەکە).  Either shape could also be a subject before a
    definite object (مامۆستا کتێبەکە دەخوێنێت, قوتابخانە کتێبەکەی نارد), so a transitive verb rules it out.
    """
    w, nxt = words[i], words[i + 1]
    if w.upos not in ("NOUN", "ADJ") or nxt.upos not in ("NOUN", "ADJ") or not _DEFINITE_ENDINGS.search(nxt.text):
        return False
    if _DEFINITE_ENDINGS.search(w.text) or w.text.endswith("کە"):
        return False  # کوڕەکە کتێبێکی …: already definite
    linked = (w.text.endswith("ە") and len(w.text) > 2) or (w.text[-1] in "اۆێ" and _vowel_letters(w.text) >= 2)
    verb = next((x for x in words[i + 2 :] if x.upos == "VERB"), None)
    return linked and (verb is None or verb.features.get("transitivity") != "transitive" or verb.features.get("voice") == "passive")


def _join_split_verbs(words: list[Word], an) -> None:
    """هەڵم گرت, ڕای گەیاند, دەست پێ دەکەم: mark the first parts, and give the last word the whole verb's reading."""
    i = 0
    while i < len(words) - 1:
        window: list[str] = []
        for w in words[i : i + 3]:
            if w.upos == "PUNCT":
                break  # never across punctuation
            window.append(w.text)
        found = an.verbs.lookup_split(window)
        if found is None:
            i += 1
            continue
        n, form = found
        for w in words[i : i + n - 1]:
            w.upos, w.features = "PART", {"verb_part": "yes"}
        agent = form.features.get("agent")
        clitic = SET2.get(agent) if isinstance(agent, str) else None
        host = next((w for w in words[i : i + n - 1] if clitic and w.text.endswith(clitic) and len(w.text) > len(clitic)), None)
        if host is not None:  # هەڵ+م گرت: the agent clitic on the preverb
            host.segmentation, host.gloss = f"{host.text[: -len(clitic)]}+{clitic}", f"PVB+A.{agent.upper()}"
            host.features = {"verb_part": "yes", "enclitic": agent, "clitic": "agent"}
        last = words[i + n - 1]
        last.lemma, last.upos = form.lemma, "VERB"
        last.features = {k: str(x) for k, x in form.features.items() if k != "pos"}
        last.features["transitivity"] = "transitive" if an.verbs.verbs[form.lemma].transitive else "intransitive"
        i += n


_AGENT_ENDINGS = {"یان": "3pl", "مان": "1pl", "تان": "2pl", "م": "1sg", "ت": "2sg", "ی": "3sg"}  # longest first


def _external_agent(v: Word) -> bool:
    f = v.features
    return (v.upos == "VERB" and f.get("agent") == "external" and f.get("transitivity") == "transitive"
            and f.get("tense") == "past" and not f.get("voice"))


def _agent_clitics(words: list[Word], an) -> None:
    """Sorani past transitive: the agent clitic closes the first phrase of the verb phrase.

    نانم خوارد, ئەوم بینی, کوڕەکە کتێبێکی نوێی خوێندەوە: the clitic sits on the last word of the object
    phrase, and an ezafe ی before it is only the ezafe.  An overt subject comes first, so when the clause
    has more than one candidate the clause-initial one is skipped.
    """
    start = 0
    for vi, v in enumerate(words):
        if v.upos in ("PUNCT", "CCONJ", "SCONJ") or (v.upos == "VERB" and not _external_agent(v)):
            start = vi + 1
            continue
        if v.upos != "VERB":
            continue
        clause, start = words[start:vi], vi + 1
        hosts = []
        for j, h in enumerate(clause):
            nxt = clause[j + 1] if j + 1 < len(clause) else v
            if h.upos in NOMINAL and nxt.upos not in NOMINAL and h.features.get("verb_part") is None:
                a = _agent_reading(h, an)
                if a is not None:
                    hosts.append((j, a))
        if len(hosts) > 1 and hosts[0][0] == 0:
            hosts = hosts[1:]
        if hosts:
            j, (a, end, person) = hosts[0]
            _set_agent(clause[j], clause[j - 1] if j else None, a, end, person)


LIGHT_VERBS = {"کردن"}  # کار کردن, باس کردن: any bare noun
# Other light verbs only with listed nouns: their bare nouns are often objects or predicates
# (پارە دەدەم, مامۆستا بوو), so وێنە گرتن is a compound but نان گرتن is not.
LIGHT_VERB_NOUNS = {
    "دان": {"هان", "گوێ", "هەوڵ", "یارمەتی", "ئەنجام", "پشوو", "فریو", "شکست", "وەڵام", "بڕیار", "سزا"},
    "بوون": {"ئاگادار", "ئامادە", "تووڕە", "دڵخۆش", "بێزار", "سەرقاڵ", "پەشیمان", "ڕازی", "تێر", "نزیک"},
    "گرتن": {"وێنە", "ئاگر", "پشوو", "تۆڵە", "ڕۆژوو"},
    "کێشان": {"جگەرە", "ئازار", "نەخشە", "هێڵ"},
    "هێنان": {"بەکار", "بەدەست", "کۆتایی"},
    "خستن": {"دوا", "ڕێک", "پەک"},
}


def _light_verb_noun(w: Word, nxt: Word | None, lang: str) -> bool:
    """کار دەکەم, کارم کرد, وێنەم گرت: a bare noun before a light verb is part of a compound verb (ئەو کارە دەکەم: an object)."""
    if lang != "ckb" or nxt is None or nxt.upos != "VERB" or w.upos not in ("NOUN", "ADJ"):
        return False
    base = w.segmentation.split("+")[0] if w.features.get("clitic") == "agent" else w.text
    if nxt.lemma in LIGHT_VERB_NOUNS:
        return base in LIGHT_VERB_NOUNS[nxt.lemma]  # listed whole: ئاگادار is ئاگا+دار
    if nxt.lemma not in LIGHT_VERBS or w.upos != "NOUN":
        return False
    extra = {k for k in w.features if k not in ("enclitic", "clitic")}
    return not extra and (w.segmentation == w.text or w.features.get("clitic") == "agent")


def _agent_reading(h: Word, an):
    for end, person in _AGENT_ENDINGS.items():
        if h.text.endswith(end) and len(h.text) > len(end) + 1:
            for a in an.analyze(h.text):
                if a.segments and a.segments[-1][0] == end and a.features.get("enclitic", "").split("|")[0] == person:
                    return a, end, person
            return None  # the longest ending decides: کتێبیان is never کتێبیا+ن
    return None


def _set_agent(h: Word, prev: Word | None, a: Analysis, end: str, person: str) -> None:
    after_ezafe = prev is not None and "ezafe" in prev.features.get("enclitic", "")
    h.lemma, h.segmentation = a.lemma, a.segmentation
    h.upos = a.pos if a.pos in NOMINAL else h.upos  # پێی لێ هەڵگرت: پێ stays the noun "foot"
    h.gloss = a.gloss.rsplit("+", 1)[0] + f"+A.{person.upper()}"
    h.features = {**a.features, "enclitic": person, "clitic": "agent"}
    if after_ezafe:
        prev.features = {**prev.features, "enclitic": "ezafe"}
        prev.gloss = prev.gloss.replace("3SG/EZ", "EZ")


def _sorani_clitics(words: list[Word], an) -> None:
    """Sorani endings the word analyser leaves whole: the goal -ە on verbs, ئەم/ئەو … -ە, the copula -ە."""
    for i, w in enumerate(words):
        if w.text.startswith("پێ") and w.features.get("adptype") == "bare" and i + 1 < len(words) and words[i + 1].text in ("لێ", "تێ"):
            w.upos, w.features = "NOUN", {}  # پێی لێ هەڵگرت: پێ is the noun "foot"
        if w.upos not in ("VERB", "PUNCT") and w.text.endswith("ە") and len(w.text) > 3 and w.text not in an.fw:
            # a listed function word stays whole: ئەمانە is "these", not ئە+مان+ە "they were staying to"
            stem = an.analyze(w.text[:-1])
            if stem and stem[0].pos == "VERB" and "person" in stem[0].features:
                a = stem[0]
                w.lemma, w.upos, w.features = a.lemma, "VERB", {**a.features, "goal": "yes"}
                w.segmentation, w.gloss = f"{w.text[:-1]}+ە", f"{a.gloss}+GOAL"
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w.text in ("لەو", "لەم", "بەو", "بەم"):  # لە + ئەو: لەو شارەدا
            w.upos, w.features = "ADP", {"adptype": "prep", "demonstrative": "yes"}
        if w.text in ("ئەم", "ئەو") and nxt and nxt.upos == "NOUN" and nxt.text.endswith(("ە", "ەی")) and len(nxt.text) > 2:
            w.upos = "DET"
            base = nxt.text.removesuffix("ی").removesuffix("ە")
            if base.endswith("ی") and base[:-1].endswith(("ا", "ۆ", "ێ", "ە", "ی", "و")):
                base = base[:-1]  # دەرگایە -> دەرگا
            plural = base.endswith("ان") and len(base) > 4
            base = base.removesuffix("ان") if plural else base
            nxt.lemma, nxt.segmentation, nxt.gloss = base, f"{nxt.text[: len(base)]}+{nxt.text[len(base) :]}", "STEM+DEM"
            nxt.features = {**nxt.features, "demonstrative": "yes", "number": "pl" if plural else "sg"}
    for i in range(len(words) - 1):
        if _definite_ezafe(words, i):
            words[i].features = {**words[i].features, "ezafe": "e"}
            words[i + 1].upos = "ADJ"
    _agent_clitics(words, an)
    if any(w.upos == "VERB" for w in words):
        return
    last = next((w for w in reversed(words) if w.upos != "PUNCT"), None)
    if last and last.upos in ("NOUN", "ADJ", "PRON") and "demonstrative" not in last.features:
        for end in ("یە", "ە"):
            if last.text.endswith(end) and len(last.text) > len(end) + 1:
                stem = last.text[: -len(end)]
                last.lemma, last.segmentation, last.gloss = stem, f"{stem}+{end}", "STEM+COP.3SG"
                last.features = {"copula": "3sg"}
                break
        else:
            first = next((w for w in words if w is not last and w.upos == "PRON"), None)
            end = _SUBJECT_ENDINGS.get(first.text) if first else None
            if end and last.text.endswith(end) and len(last.text) > len(end) + 1:  # تۆ زیرەکیت
                stem = last.text[: -len(end)]
                last.lemma, last.segmentation, last.gloss = stem, f"{stem}+{end}", f"STEM+COP.{_PERSON[end].upper()}"
                last.features = {"copula": _PERSON[end]}


def _kmr_vowel_copula(words: list[Word]) -> None:
    """me and ne at the end of a sentence with no verb, after a word ending in a vowel, are the copula
    (Ez mamoste me, Em mamoste ne), not the pronoun "we" or the negation."""
    content = [w for w in words if w.upos != "PUNCT"]
    if len(content) < 2 or any(w.upos == "VERB" or w.features.get("copula") for w in content):
        return
    last, before = content[-1], content[-2]
    person = {"me": "1sg", "ne": "pl"}.get(last.text.lower())
    if person and before.upos in NOMINAL and before.text[-1:].lower() in "aeêiîouû" and not before.features.get("ezafe"):
        last.upos, last.lemma, last.segmentation, last.features = "AUX", last.text.lower(), last.text, {"copula": "yes", "person": person}


def _apply(sentence: str, toks, issues: list[dict]) -> str:
    """*sentence* with each issue's replacement in place of the tokens it covers."""
    out = sentence
    for i in sorted(issues, key=lambda i: i["start"], reverse=True):
        a, b = toks[i["start"] - 1].start, toks[i["end"] - 1].end
        new = i["replacement"]
        if out[a:b][:1].isupper():
            new = new[:1].upper() + new[1:]
        out = out[:a] + new + out[b:]
    return out if issues else ""


def _explain_position(w: Word, words: list[Word], lang: str) -> str:
    if w.head == 0:
        return f"Word {w.id} of {len(words)}, the root."
    head = words[w.head - 1]
    gap = abs(w.id - w.head)
    side = "before" if w.id < w.head else "after"
    reading = " (reading right to left)" if lang == "ckb" else ""
    return f"Word {w.id} of {len(words)}{reading}; it comes {side} its head “\u2068{head.text}\u2069”, {gap} word{'s' * (gap != 1)} away."


def parse(sentence: str, lang: str | None = None, person_order: str = "both") -> Parse:
    """*person_order* (Sorani only): see CkbAnalyzer; ``"both"``, ``"agent_last"``, ``"agent_first"`` or ``"agent_last_3sg"``."""
    from . import _lang

    lang = _lang(sentence, lang)
    key = (lang, person_order if lang == "ckb" else "")
    if key not in _ANALYZERS:
        _ANALYZERS[key] = _analyzer(lang, person_order)
    an = _ANALYZERS[key]
    toks = tokenize(sentence)
    cands = [an.analyze(t.text) if t.kind != "punct" else [] for t in toks]
    words: list[Word] = []
    for i, t in enumerate(toks):
        if t.kind == "punct" or not cands[i]:
            words.append(Word(i + 1, t.text, t.text, "PUNCT" if t.kind == "punct" else "X", t.text, "", {}))
            continue
        prev = words[-1] if words else None
        after_prep = bool(prev and prev.upos == "ADP" and prev.features.get("adptype") == "prep")
        nxt = cands[i + 1] if i + 1 < len(toks) else None
        a = _choose(cands[i], nxt, after_prep, lang)
        if t.kind == "number":
            a = Analysis(t.text, t.text, "NUM")
        words.append(Word(i + 1, t.text, a.lemma, a.pos, a.segmentation, a.gloss, dict(a.features)))
    if lang == "ckb":
        _join_split_verbs(words, an)
        _sorani_clitics(words, an)
    else:
        _kmr_vowel_copula(words)
    p = Parse(sentence, lang, words)
    if not words:
        return p
    _attach(p)
    if lang == "ckb":
        from .skills_ckb.syntax import agreement_warnings

        p.notes += agreement_warnings(words, an.verbs)
    else:
        from .skills_kmr.checks import agreement_issue, copula_issues

        p.issues = copula_issues(words) + agreement_issue(words, p.alignment, an.verbs)
        p.correction = _apply(sentence, toks, p.issues)
        for i in p.issues:  # the other reading, when the check offers two
            i["alternative_sentence"] = _apply(sentence, toks, [{**i, "replacement": i["alternative"]}]) if i["alternative"] else ""
    for w in words:
        w.relation, w.meaning = RELATIONS[w.deprel]
        if w.deprel == "root" and w.upos != "VERB":
            w.relation, w.meaning = "predicate", "the main statement of the sentence: the other words depend on it"
        w.pos_name = POS_NAMES.get(w.upos, w.upos.lower())
        kmr, ckb = RELATION_TERMS.get(w.deprel, ("", ""))
        if w.deprel == "nsubj" and words[w.head - 1].upos != "VERB":
            ckb = "نیهاد"  # the subject of a predicate
        if w.deprel == "root" and w.upos != "VERB":
            ckb = "تەواوکەری کاری ناتەواو"
        w.relation_terms = {"en": w.relation, "kmr": kmr, "ckb": ckb}
        w.pos_terms = dict(zip(("en", "kmr", "ckb"), (w.pos_name, *POS_TERMS.get(w.upos, ("", "")))))
        w.kurdish = w.relation_terms[lang] or (w.pos_terms[lang] if w.deprel in ("root", "dep") else "")
        w.position = _explain_position(w, words, lang)
        w.detail = _detail(w, p)
        w.explanation = f"{w.relation.capitalize()}: {w.meaning}. {w.position} {w.detail}"
    return p


def _detail(w: Word, p: Parse) -> str:
    feats = [FEATURE_NAMES[k][v] for k, v in w.features.items() if k in FEATURE_NAMES and v in FEATURE_NAMES[k]]
    out = f"It is {'an' if w.pos_name[0] in 'aeiou' else 'a'} {w.pos_name}"
    out += f" ({', '.join(feats)})." if feats else "."
    if w.segmentation != w.text and "+" in w.segmentation:
        out += f" Its parts: {w.segmentation} = {w.gloss}."
    if w.features.get("goal"):
        out += " The ending -ە on the verb marks the goal of the motion (\u2068دەچمە ماڵەوە\u2069: I go home)."
    if w.features.get("demonstrative"):
        out += " With \u2068ئەم\u2069 / \u2068ئەو\u2069 before it, the ending -ە completes the demonstrative: “this / that …”."
    if w.features.get("copula") and w.upos != "AUX":
        out += " The ending is the copula “is”: the word is the predicate of the sentence."
    if p.alignment and p.alignment.get("alignment") == "ergative":
        if w.deprel == "nsubj":
            out += " In this past transitive (ergative) clause the subject, the agent, is in the oblique case."
        elif w.deprel == "obj":
            out += " In this ergative clause the object is in the direct case, and the verb agrees with it."
    if w.features.get("ezafe") or "ezafe" in w.features.get("enclitic", ""):
        out += " It ends in the ezafe, which joins it to the modifier after it."
    if w.features.get("clitic") == "agent":
        out += (f" The ending -{w.segmentation.rsplit('+', 1)[-1]} is the agent clitic ({w.features['enclitic']}) of the past"
                " transitive verb: it marks who did the action, on the first phrase of the verb phrase (⁨نانم خوارد⁩: I ate bread).")
    if w.features.get("order") in ("agent_last", "agent_first"):
        agent, obj = w.features.get("agent", ""), w.features.get("object", "").split("|")[0]
        where = "last, after the object" if w.features["order"] == "agent_last" else "first, right after the stem"
        out += (f" Both person markers are on the verb: the agent ({agent}) and the object ({obj}). Sources disagree on which"
                f" comes last when the agent is third person; this reading puts the agent {where}"
                " (⁨گرتمی⁩ or ⁨گرتیم⁩: he caught me). The person-marker order setting chooses the reading.")
    if w.deprel == "root" and w.upos == "VERB" and p.alignment:
        al = p.alignment
        if al.get("alignment") == "ergative":
            out += (" The verb is past and transitive, so the clause is ergative: the agent takes the oblique case,"
                    " and the verb agrees with the object.")
        elif al.get("alignment") == "accusative":
            out += " The clause is accusative: the subject is in the direct case and the verb agrees with it."
        if al.get("agreement_ok") is False:
            out += " Agreement problem: " + "; ".join(al.get("notes", [])) + "."
    if w.deprel == "root" and w.upos == "VERB" and p.lang == "ckb" and w.features.get("alignment") == "ergative":
        agent = w.features.get("agent")
        out += " The verb is past and transitive: in Sorani the agent is marked by a person clitic"
        out += f" ({agent})." if agent and agent != "external" else ", which may sit on an earlier word."
    return out


def _case(w: Word) -> str:
    """Kurmanji case of a nominal: oblique, or direct (unmarked)."""
    return "obl" if w.features.get("case") == "obl" else "dir"


def _kmr_alignment(p: Parse) -> None:
    """Run the split-ergativity check first and give its agent and object their case, so a noun the
    lexicon does not know (Nermînê pirtûk xwend) or an infinitive-like verb (Min cil şûştin) is read
    the same way by the parse as by the check."""
    from .skills_kmr.syntax import detect_alignment

    al = detect_alignment(p.sentence)
    p.alignment = al.to_dict()
    content = [w for w in p.tokens if w.upos != "PUNCT"]

    def word(arg):
        if arg is None or arg.index >= len(content) or content[arg.index].text.lower() != arg.token.lower():
            return None
        return content[arg.index]

    verb = next((w for w in content if al.verb and w.text.lower() == al.verb.lower()), None)
    if verb is None or verb.upos != "VERB":
        return
    if al.transitive is not None:
        verb.features["transitivity"] = "transitive" if al.transitive else "intransitive"
    if al.alignment:
        verb.features["alignment"] = al.alignment
    if al.verb_person and "person" not in verb.features:
        verb.features["person"] = al.verb_person
    if al.alignment != "ergative":
        return
    args = [(word(al.agent), "obl"), (word(al.object), "dir")]
    heads = {id(w) for w, _ in args if w is not None} | {id(verb)}
    for w, case in args:
        if w is None or w.upos not in ("NOUN", "PROPN", "PRON"):
            continue
        i = content.index(w)
        if i and content[i - 1].features.get("ezafe"):
            continue  # a possessor or modifier after ezafe, not an argument
        w.features["case"] = case
        # -ê read as ezafe before the other argument or the verb is the oblique ending
        if i + 1 < len(content) and id(content[i + 1]) in heads:
            w.features.pop("ezafe", None)


def _attach(p: Parse) -> None:
    ws, lang = p.tokens, p.lang
    if lang == "kmr" and any(w.upos == "VERB" for w in ws):
        _kmr_alignment(p)
    n = len(ws)
    verbs = [w for w in ws if w.upos == "VERB"]
    finite = [w for w in verbs if "person" in w.features or "agent" in w.features or "tense" in w.features] or verbs
    cop = next((w for w in ws if w.upos == "AUX" and w.features.get("copula")), None) if not verbs else None
    pred = next((w for w in reversed(ws[: cop.id - 1]) if w.upos != "PUNCT"), None) if cop else None
    # "V1 û V2": coordinated verbs; the first is the root and the later ones are its conjuncts
    coordinated = len(finite) > 1 and any(
        w.upos == "CCONJ" and finite[0].id < w.id < finite[-1].id for w in ws)
    # کە بەهار هات، دەچم: a verb after a subordinator is not the main verb
    opened = {}
    if lang == "ckb":
        for v in finite:
            mark = next((w for w in reversed(ws[: v.id - 1]) if w.upos in ("SCONJ", "VERB")), None)
            if mark is not None and mark.upos == "SCONJ":
                opened[v.id] = mark
        if len(opened) == len(finite):
            opened = {}  # nothing left for a main verb: ئەگەر هات؟
    main = [v for v in finite if v.id not in opened]
    if pred is not None:
        root = pred
    elif main:
        root = main[0] if coordinated else main[-1]
    else:
        root = ([w for w in ws if w.upos != "PUNCT"] or ws)[-1]
    root.head, root.deprel = 0, "root"
    attached = {root.id}

    def link(w: Word, head: Word, rel: str) -> None:
        w.head, w.deprel = head.id, rel
        attached.add(w.id)

    if cop is not None and pred is not None:
        link(cop, root, "cop")
    elif root.upos != "VERB" and not root.features.get("copula"):
        p.notes.append("No verb was recognised; the last word is taken as the predicate (often a noun or adjective"
                       + (" followed by the copula e / ye, written apart)." if lang == "kmr" else " with the copula -ە)."))
    for v in main:
        if v is root:
            continue
        cc = next((w for w in reversed(ws[: v.id - 1]) if w.upos == "CCONJ" and w.id > root.id), None)
        if coordinated and cc is not None:
            link(v, root, "conj")
            link(cc, v, "cc")

    def next_nominal(i: int) -> Word | None:
        for w in ws[i:]:
            if w.upos in NOMINAL:
                return w
            if w.upos not in ("DET", "ADP"):  # ji bo te: both adpositions mark "te"
                return None
        return None

    def clause_head(w: Word) -> Word:
        """The verb of the clause a word belongs to: the nearest verb after it, else the root.

        پیاوەکەی کە نانی خوارد: a word before the subordinator is outside that clause.
        """
        return next((v for v in finite if v.id > w.id and (v.deprel in ("root", "conj") or v.id in opened and opened[v.id].id <= w.id)), root)

    for v in finite:
        if v.id in opened:
            mark = opened[v.id]
            before = ws[mark.id - 2] if mark.id > 1 else None
            if mark.text == "کە" and before is not None and before.upos in NOMINAL and before.text.endswith("ی"):
                link(v, before, "acl:relcl")
            elif mark.text == "کە" and root.lemma in ("گوتن", "وتن", "زانین", "بڕیاردان"):
                link(v, root, "ccomp")
            else:
                link(v, root, "advcl")

    for i, w in enumerate(ws):
        if w.id in attached:
            continue
        if w.features.get("verb_part"):  # هەڵم گرت: a preverb; بەکارم هێنا, دەستم پێ کرد: the noun of a compound verb
            part = w.segmentation.split("+")[0] if w.features.get("clitic") == "agent" else w.text
            link(w, next(x for x in ws[i + 1 :] if x.upos == "VERB"), "compound:prt" if part in PREVERBS else "compound:lvc")
        elif _light_verb_noun(w, ws[i + 1] if i + 1 < n else None, lang):
            link(w, ws[i + 1], "compound:lvc")
        elif w.upos == "PUNCT":
            link(w, root, "punct")
        elif w.upos == "ADP" and w.features.get("adptype") == "prep":
            noun = next_nominal(i + 1)
            if noun is not None:  # also the predicate: من لە ماڵدام
                link(w, noun, "case")
                if noun.id not in attached:
                    link(noun, clause_head(noun), "obl")
            else:  # stranded, its object is a clitic elsewhere: نامەکەی بۆ هێنام
                link(w, clause_head(w), "obl")
        elif w.upos == "ADP" and w.features.get("adptype") == "bare":  # پێی وت, دەستم لێ دا
            link(w, clause_head(w), "obl")
        elif w.upos == "ADP":  # postposition: closes the preceding noun phrase
            prev = next((x for x in reversed(ws[:i]) if x.upos in NOMINAL), None)
            if prev is not None:
                link(w, prev, "case")
                if prev.id not in attached:
                    link(prev, clause_head(prev), "obl")
        elif w.upos in ("DET", "NUM"):
            noun = next_nominal(i + 1)
            if noun is not None:
                link(w, noun, "det" if w.upos == "DET" else "nummod")
    # ezafe: the word after an ezafe-marked noun modifies it (chains: nan-ê germ-ê xweş)
    for i, w in enumerate(ws[:-1]):
        ez = w.features.get("ezafe") or "ezafe" in w.features.get("enclitic", "")
        nxt = ws[i + 1]
        if not ez and lang == "ckb" and w.upos == "NOUN" and w.text.endswith("ی") and w.segmentation == w.text and nxt.upos == "ADJ":
            ez = True  # قوتابی باش: the ezafe ی written once after a stem in ی (standard قوتابیی باش)
        if ez and nxt.upos in NOMINAL and nxt is not root and nxt.id not in attached:
            rel = "amod" if nxt.upos == "ADJ" else "nmod:poss" if nxt.upos == "PRON" else "nmod"
            link(nxt, w, rel)

    # core arguments, clause by clause
    clause_verbs = [x for x in finite if x.deprel in ("root", "conj") or x.id in opened]
    for v in (clause_verbs if root.upos == "VERB" else [root]):
        args = [w for w in ws if w.id not in attached and w.upos in NOMINAL and w.id < v.id and clause_head(w) is v]
        transitive = v.features.get("transitivity") == "transitive"
        ergative = lang == "kmr" and transitive and v.features.get("alignment") == "ergative"
        subj = obj = None
        if v.upos != "VERB":
            subj = args[0] if args else None
        elif ergative:  # past transitive: oblique agent, direct object
            subj = next((w for w in args if _case(w) == "obl"), None)
            obj = next((w for w in args if _case(w) == "dir" and w is not subj), None)
        elif lang == "kmr":
            subj = next((w for w in args if _case(w) == "dir"), None) or (args[0] if args else None)
            obj = next((w for w in args if w is not subj), None) if transitive else None
        else:
            host = args[-1] if args and transitive and v.features.get("agent") == "external" else None
            if host is not None:  # past transitive: the agent clitic sits on the stated object
                obj = host
                subj = next((w for w in args if w is not host), None)
            elif (transitive and v.features.get("agent") in ("1sg", "2sg", "3sg", "1pl", "2pl", "3pl")
                  and v.features.get("tense") in ("past", "present_perfect") and "object" not in v.features):
                # the agent is on the verb (نان خواردم, nonstandard; خواردوومە): a noun before it is the object
                agent = v.features["agent"]
                subj = next((w for w in args if w.upos == "PRON" and w.features.get("person") == agent), None)
                obj = next((w for w in reversed(args) if w is not subj), None)
            else:
                # free order: a pronoun whose person matches the verb is the subject (نان من دەخۆم, نان دەخۆم من)
                person = v.features.get("person", "")
                late = [w for w in ws if w.id > v.id and w.id not in attached and w.upos == "PRON" and person and w.features.get("person", "-") in person]
                args = args + late[:1]
                third = not person or "3" in person  # ئەو کارە دەکەم: a noun is third person, so not the subject of دەکەم
                fallback = args[0] if args and (third or args[0].upos == "PRON") else None
                subj = next((w for w in args if w.upos == "PRON" and person and w.features.get("person", "-") in person), fallback)
                obj = next((w for w in args if w is not subj and w.id < v.id), None) if transitive else None
        passive = lang == "ckb" and v.features.get("voice") == "passive"
        for w in args:
            link(w, v, ("nsubj:pass" if passive else "nsubj") if w is subj else "obj" if w is obj else "obl")
    for w in ws:
        if w.id in attached:
            continue
        head = clause_head(w)
        if w.upos == "PUNCT":
            link(w, root, "punct")
        elif w.upos in NOMINAL:
            link(w, head, "obl")  # after the verb: typically a goal (Ez diçim malê)
        elif w.upos in ("ADV", "PART"):
            link(w, head, "advmod")
        elif w.upos == "AUX":
            link(w, head, "aux")
        elif w.upos == "CCONJ":
            link(w, head, "cc")
        elif w.upos == "SCONJ":
            link(w, head, "mark")
        else:
            link(w, head, "dep")
    # conjoined nominals: "A û B" -> B is a conjunct of A, û marks B
    for i, w in enumerate(ws):
        if w.upos == "CCONJ" and 0 < i < n - 1 and w.head == root.id:
            left, right = ws[i - 1], ws[i + 1]
            if right is not root and right.deprel != "conj" and right.upos == left.upos and right.upos in NOMINAL:
                w.head, w.deprel = right.id, "cc"
                right.head, right.deprel = left.id, "conj"
    _coordinated_controller(p)
    if any(w.upos == "VERB" and w.deprel == "dep" for w in ws):
        p.notes.append("The sentence has more than one verb; some clauses are attached to the main verb without"
                       " being classified.")
    roles = sorted((w.id, w.deprel) for w in ws if w.deprel in ("nsubj", "obj") and w.head == root.id)
    if root.upos == "VERB":
        names = {"nsubj": "subject", "obj": "object"}
        p.order = " ".join([names[r] for i, r in roles if i < root.id] + ["verb"] + [names[r] for i, r in roles if i > root.id])
    p.notes.append("Rule-based analysis built on zimankit's morphology: reliable for simple clauses, approximate for"
                   " complex ones.")


def _coordinated_controller(p: Parse) -> None:
    """"Ez û tu diçin": a plural verb is right for coordinated arguments, so it is not an agreement error."""
    al = p.alignment
    if not al or al.get("agreement_ok") is not False:
        return
    arg = al.get("agent") if al.get("controller") == "subject" else al.get("object")
    word = next((w for w in p.tokens if arg and w.text == arg["token"]), None)
    if word and any(w.deprel == "conj" and w.head == word.id for w in p.tokens):
        al["agreement_ok"] = None
        al["notes"] = [f"the {al['controller']} is coordinated, so its person is not checked"]
