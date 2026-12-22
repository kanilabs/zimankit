"""Copula checks for Kurmanji sentences without a verb.

Warnings with a suggested correction, not verdicts.  Standard Kurmanji writes the present copula
"to be" as a word of its own, and its form depends on the person and on how the word before it ends:

    person   after a consonant   after a vowel
    1sg      im                  me             Ez dilêr im.     Ez mamoste me.
    2sg      î                   yî             Tu dilêr î.      Tu mamoste yî.
    3sg      e                   ye             Ew dilêr e.      Navê min Rojda ye.
    plural   in                  ne             Em dilêr in.     Em mamoste ne.

The checks find:

* the copula joined to its word: navê min dilêre (dilêr e), rojdaye (rojda ye);
* the consonant form after a vowel, joined or apart: rojdae, rojda e (rojda ye);
* the vowel form after a consonant: dilêr ye (dilêr e);
* a copula that does not agree with a subject pronoun: Ez baş e (Ez baş im);
* no copula at all in a sentence that has a subject and a predicate: Navê min Rojda. (Rojda ye).

``agreement_issue`` turns the split-ergativity check's agreement problem into a suggestion: the verb
form of the same tense for the person it should agree with (Min tu dîtim: dîtî; Ez hatin: hatim).

The parser runs without a full lexicon, so when a word could be a whole word or a word plus the
copula (dilêre: dilêr + e, or a word dilêre), the check offers both readings.
"""

from __future__ import annotations

from .morphology import COMMON_ADJECTIVES, VOWELS, function_words
from .verbs import conjugate

COPULA = {"1sg": ("im", "me"), "2sg": ("î", "yî"), "3sg": ("e", "ye"), "pl": ("in", "ne")}
_SUBJECT_PERSON = {"ez": ("1sg",), "tu": ("2sg",), "em": ("pl",), "hûn": ("pl",), "ew": ("3sg", "pl"), "ev": ("3sg", "pl")}
_PREDICATE = {"NOUN", "PROPN", "ADJ", "X", "NUM"}


def copula_form(word: str, person: str) -> str:
    """The copula that follows *word* for *person*: ``copula_form("rojda", "3sg") == "ye"``."""
    return COPULA[person][1 if word[-1:].lower() in VOWELS else 0]


def _person_of(form: str) -> str:
    return next(p for p, forms in COPULA.items() if form in forms)


def _known(stem: str) -> bool:
    return stem in COMMON_ADJECTIVES or stem in function_words()


def _issue(start: int, end: int, found: str, replacement: str, message: str, alternative: str = "") -> dict:
    return {"start": start, "end": end, "found": found, "replacement": replacement, "alternative": alternative, "message": message}


def copula_issues(words: list) -> list[dict]:
    """Copula problems in a parsed sentence; *words* have ``id``, ``text``, ``upos`` and ``features``.

    Each issue: ``start``/``end`` (the token ids it covers), ``found``, ``replacement`` (the suggested
    text for those tokens), ``alternative`` (a second reading, or "") and ``message``."""
    content = [w for w in words if w.upos != "PUNCT"]
    if len(content) < 2 or any(w.upos == "VERB" for w in content):
        return []
    first = content[0].text.lower()
    persons = _SUBJECT_PERSON.get(first) if content[0].upos == "PRON" else None
    allowed = persons or ("3sg", "pl")
    cop = next((w for w in content if w.upos == "AUX" and w.features.get("copula")), None)
    if cop is not None:
        return _separate(words, cop, persons)
    pred = content[-1]
    before = content[-2]
    if pred.upos not in _PREDICATE or before.features.get("ezafe") or before.upos in ("ADP", "CCONJ", "DET"):
        return []
    return _joined(pred, allowed)


def _separate(words: list, cop, persons) -> list[dict]:
    """A copula written apart: check its shape against the word before it, and its person against the subject."""
    if cop.id < 2:
        return []
    pred = words[cop.id - 2]
    form = cop.text.lower()
    person = _person_of(form) if any(form in f for f in COPULA.values()) else None
    if person is None or pred.upos == "PUNCT":
        return []
    if persons and person not in persons:
        right = copula_form(pred.text, persons[0])
        subject = words[0].text
        return [_issue(cop.id, cop.id, cop.text, right,
                       f"The subject {subject} needs the copula {right}, not {cop.text}: {pred.text} {right}.")]
    right = copula_form(pred.text, person)
    if form != right:
        after = "a vowel" if pred.text[-1:].lower() in VOWELS else "a consonant"
        return [_issue(cop.id, cop.id, cop.text, right,
                       f"After {after} the copula is {right}, not {cop.text}: {pred.text} {right}.")]
    return []


def _joined(pred, allowed) -> list[dict]:
    """The last word of a sentence with no verb and no copula: the copula is joined to it, or missing."""
    word = pred.text
    low = word.lower()
    for person in allowed:
        cons, vow = COPULA[person]
        for form in (vow, cons):  # longest reading first: rojdaye is rojda + ye
            stem = word[: -len(form)]
            if not low.endswith(form) or len(stem) < 2:
                continue
            stem_vowel = stem[-1].lower() in VOWELS
            if form == cons and stem_vowel:  # rojdae: a vowel before e, so the form is ye, written apart
                right = f"{stem} {vow}"
                return [_issue(pred.id, pred.id, word, right,
                               f"{word} looks like {stem} + the copula “is”. After a vowel the copula is {vow},"
                               f" and it is written as a separate word: {right}.")]
            if form == vow and not stem_vowel:
                continue  # dilêrye is not a copula reading
            right = f"{stem} {form}"
            if _known(stem.lower()):
                return [_issue(pred.id, pred.id, word, right,
                               f"The copula “is” is written as a separate word: {right}, not {word}.")]
            whole = f"{word} {copula_form(word, person)}"
            return [_issue(pred.id, pred.id, word, right,
                           f"If {word} is {stem} + the copula “is”, write the copula apart: {right}. If {word} is one"
                           f" word, the sentence still needs the copula: {whole}.", whole)]
    if pred.upos == "NUM":
        return []
    person = allowed[0]
    right = f"{word} {copula_form(word, person)}"
    return [_issue(pred.id, pred.id, word, right,
                   f"The sentence has no verb and no copula. A Kurmanji sentence of the form “X is Y” needs the"
                   f" copula after the predicate: {right}.")]


_SAME = ("tense", "aspect", "mood", "polarity", "agreement")


def agreement_issue(words: list, alignment: dict | None, verbs) -> list[dict]:
    """The verb form that agrees, when *alignment* (``detect_alignment(...).to_dict()``) found that the
    verb does not agree with its controller and the controller's person is clear."""
    if not alignment or alignment.get("agreement_ok") is not False:
        return []
    target = alignment.get("agent" if alignment.get("controller") == "subject" else "object")
    if not target or target.get("person") not in COPULA:
        return []
    verb = next((w for w in words if w.upos == "VERB" and w.text == alignment.get("verb")), None)
    if verb is None or verb.lemma not in verbs.verbs:
        return []
    read = next((f.features for f in verbs.lookup(verb.text.lower()) if f.features.get("person") == alignment.get("verb_person")), None)
    if read is None:  # the reading the check used: hatin is the infinitive and the 3pl past
        return []
    want = {k: read[k] for k in _SAME if k in read}
    right = next((f.form for f in conjugate(verbs.verbs[verb.lemma])
                  if f.features.get("person") == target["person"] and all(f.features.get(k) == x for k, x in want.items())), None)
    if not right or right == verb.text.lower():
        return []
    role = "subject" if alignment["controller"] == "subject" else "object (the clause is ergative, so the verb agrees with it)"
    return [_issue(verb.id, verb.id, verb.text, right,
                   f"The verb agrees with the {role}: {target['token']} is {target['person']}, so the verb is {right}, not {verb.text}.")]
