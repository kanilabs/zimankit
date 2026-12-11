"""zimankit - Kurdish (Central ckb / Northern kmr) NLP skills.

Quick API::

    from zimankit import analyze, normalize, parse, to_ipa, identify
    analyze("کتێبەکەم")[0].segmentation   # 'کتێب+ەکە+م'
    to_ipa("jinekê")                        # 'ʒɪnɛkeː'
    parse("Ew baş e.").tokens[1].deprel     # 'root'
"""

from __future__ import annotations

__version__ = "0.7.0"

from .shared_utils.lid import identify
from .shared_utils.text_helpers import detect_script


def _lang(text: str, lang: str | None) -> str:
    if lang:
        return lang
    script = detect_script(text)
    # text with no letters (١٢٪, ٣٠/٤) goes by its digits and signs: Arabic-script ones are Sorani
    if script == "arabic" or (script == "none" and any("؀" <= c <= "ۿ" for c in text)):
        return "ckb"
    return "kmr"


def normalize(text: str, lang: str | None = None) -> str:
    if _lang(text, lang) == "ckb":
        from .skills_ckb.orthography import normalize as f
    else:
        from .skills_kmr.orthography import normalize as f
    return f(text)


def to_ipa(word: str, lang: str | None = None) -> str:
    if _lang(word, lang) == "ckb":
        from .skills_ckb.phonology_ipa import to_ipa as f
    else:
        from .skills_kmr.phonology_ipa import to_ipa as f
    return f(word)


_ANALYZERS: dict = {}


def analyze(word: str, lang: str | None = None, person_order: str = "both"):
    """Ranked analyses of *word*.  *person_order* (Sorani only) picks the order of two person markers
    on a past verb, where the sources disagree: ``"both"``, ``"agent_last"`` (گرتمی "he caught me")
    ``"agent_first"`` (گرتیم "he caught me") or ``"agent_last_3sg"`` (agent last only for "he/she":
    گرتمی "he caught me" but گرتیانم "they caught me"); see docs/10-ckb-verbs.md."""
    lg = _lang(word, lang)
    key = (lg, person_order if lg == "ckb" else "")
    if key not in _ANALYZERS:
        if lg == "ckb":
            from .skills_ckb.morphology import CkbAnalyzer

            _ANALYZERS[key] = CkbAnalyzer(person_order=person_order)
        else:
            from .skills_kmr.morphology import KmrAnalyzer

            _ANALYZERS[key] = KmrAnalyzer()
    return _ANALYZERS[key].analyze(word)


def parse(sentence: str, lang: str | None = None, person_order: str = "both"):
    """Dependency structure of a sentence: see zimankit.dependency."""
    from .dependency import parse as f

    return f(sentence, lang, person_order)


__all__ = ["analyze", "normalize", "parse", "to_ipa", "identify", "detect_script", "__version__"]
