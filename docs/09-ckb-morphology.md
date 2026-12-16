<!-- nav:top -->
[← Central Kurdish: phonology and IPA (G2P)](08-ckb-phonology-ipa.md) · [⌂ Contents](00-index.md) · [Central Kurdish: verbs →](10-ckb-verbs.md)
<!-- nav:top -->

# Central Kurdish: morphology

**On this page:** [Nominal template](#nominal-template) · [Scoring](#scoring) · [Ambiguities kept on purpose](#ambiguities-kept-on-purpose) · [Ordinal numerals](#ordinal-numerals) · [Without a lexicon](#without-a-lexicon)

`skills_ckb/morphology.py` — a generate-and-rank analyzer.

## Nominal template

```
[PREP] STEM [DERIV] [CMP] [NUM/DEF] [ENCLITIC] [ADD] [POSTP] [ە/یە]
 لە    ماڵ                ەکان       مان        یش    دا     -> لەماڵەکانمانیشدا "in our houses too"
```

| slot | after consonant | after vowel | meaning |
|---|---|---|---|
| DEF.SG | ەکە پیاوەکە | کە / یەکە دەرگاکە، ماسییەکە | the (نیشانەی ناسراوی) |
| DEF.PL | ەکان | کان / یەکان | the (pl) |
| INDEF | ێک پیاوێک | یەک دەرگایەک | a (نیشانەی نەناسراوی) |
| PL | ان پیاوان | یان | plural (نیشانەی کۆ) |
| ENCLITIC | م ت ی مان تان یان | same | my, your … / agent of past transitive (جێناوی لکاو) |
| ADD | یش | ش | too, also |
| POSTP | ەوە، دا، ڕا | وە، دا | circumposition halves (لە … دا "in"; پاشبەند) |

Nouns in وو take the after-consonant endings: خانووەکە, خانووێک, خانووان.

Also recognised:

* **Final ە/یە** (`کوردە`, `مامۆستایە`, `ماڵدایە`, `چاکترە`). One word cannot show which job it does: copula, definite ezafe, demonstrative, vocative or short definite. So it gets the tag `E` and the feature `copula=3sg|ezafe.def|dem|voc|def.short`, and the next word and any ئەم/ئەو decide. A word listed in the lexicon stays whole.
* **Person copula after -دا**: `ماڵ+دا+م` "I am at home" (`copula=1sg`). Elsewhere the same endings are the enclitics, so `باشم` is "my good" here. The sentence parser reads `تۆ زیرەکیت` as a copula when the subject pronoun's person matches.
* **Other indefinites**: `چرایێک`, `کەسانێک`, and with a known stem `کوڕێ`, `کوڕەک`. `ێ` also marks a place (`لە تارانێ`); it is the same segment, so it is tagged `POSTP.E` with `postposition=e|indef`.
* **Vocative**: feminine `کچێ` gets a second reading `VOC` with `vocative=f`, ranked just below the indefinite. Plural `کچینە`, `کوڕینە` is `VOC.PL` with `vocative=pl number=pl`, ranked low because it is rare in running text; a stem that is not a noun or adjective, or whose ین form is common (an adjective in ین, a verb such as `دۆزین`), gets none. Both need a listed stem and no other suffix, a listed word such as `شیرینە` stays whole, and a word with a verb reading (`دەبینە`) gets no vocative. Masculine `کوڕە` is the `voc` value of final ە. These forms are recognised, not generated, and the lexicon build never accepts a form on a vocative reading.
* **Plural -گەل**: `کوڕگەل`. An ە-final noun is recognised in the plural without its ە (`پەنجەر+ان` → `پەنجەرە`), though the sources differ on that form, so `decline` leaves the cell empty.
* **Contracted definite**: `ماس+ێکە` → `ماسی`.
* **Adverbs of manner**, when the middle is known: `بە+خێرا+یی`, `بە+جوان+ی`.
* **Derivation**: `سنە+یی`, `ڕەش+ایی`, and with a known remainder the prefixes `بێ+کار`, `نا+دیار`, `هاو+کار`.
* **Compounds** of two known words, with the linkers ەو او بە ە و or none: `گوڵ+ە+گەنم`, `دەم+و+چاو`, `شار+ەو+شار`. They score below any known stem, and inflected compounds (`گوڵەگەنمەکە`) are not split.
* **پێ, لێ, تێ, بۆ + clitic** are adpositions: `پێ+م`, `لێ+ی`, `بۆ+مان`.
| CMP | تر، ترین | | comparative, superlative (پلەی بەراورد، پلەی باڵا) |
| DERIV | ایەتی، ێتی، ی، یی، ایی، انە، ستان، کار، دار، گەر، چی، وان، ساز، مەند، ناک، خانە، زانی، ناسی، ۆکە، ۆڵە، یلە | | abstract, nisba, adverbial, place, agent, possessor |

**Vowel- vs consonant-final is phonological**, not orthographic: `پیاو` ends in the consonant /w/ (→ `پیاوەکە`), `کوردی` in the vowel /iː/ (→ `کوردییەکە`). `_ends_with_vowel` treats final `و`/`ی` after a vowel letter as glides.

After a stem in a vowel, `یەکە` and `یەکان` are preferred to an ezafe stem in `ی` + `ەکە`. This holds even when the ezafe form is listed from the corpora: `نامەیەکە` is `نامە` + `یەکە`, not `نامەی` + `ەکە`.

Prepositions are written apart in the standard (`لە ماڵەکانمانیشدا`). The analyzer also accepts them attached (`لەماڵ…`), which is common on the web.

## Scoring

| evidence | score |
|---|---|
| stem is a lexicon lemma | +5 + log(freq)/4 |
| stem is a function word | +4 |
| unknown stem | −3 + log(freq)/3 |
| each affix | −0.4; +0.9 if ≥ 3 letters, +0.4 if 2 letters |
| one-letter affix on an unknown stem | −0.5 |
| one-letter enclitic right after DEF/PL | +0.6 |
| derivational suffix on an unknown stem | −1.5 |
| verb paradigm hit (reference verb) | 7.0 (lexicon-derived verb 5.5) |

So `کتێبەکەم` → `کتێب+ەکە+م` even with an empty lexicon (long `ەکە` is reliable), while `کوردی` stays a lemma when it is in the lexicon instead of becoming `کورد+ی`.

```python
from zimankit.skills_ckb.morphology import CkbAnalyzer
an = CkbAnalyzer()                       # pass SimpleLexicon(...) for best results
a = an.best("کتێبەکەم")
a.segmentation, a.gloss, a.features
# ('کتێب+ەکە+م', 'STEM+DEF.SG+1SG', {'definite': 'def', 'number': 'sg', 'enclitic': '1sg'})
```

## Ambiguities kept on purpose

* final `ی`: ezafe *or* 3sg enclitic (`ماڵی باوکم` vs `ماڵی`) → feature `enclitic=3sg|ezafe`. In a sentence the parser settles it: before a past transitive verb the clitic that closes the object phrase is the agent (`enclitic=3sg`, `clitic=agent`), and an ezafe ی before it becomes `enclitic=ezafe` ([chapter 22](22-sentence-structure.md)).
* `یان`: plural after a vowel *or* 3pl enclitic — both readings are returned, ranked.
* final `ە`/`یە`: copula, definite ezafe, demonstrative, vocative or short definite → feature `copula=3sg|ezafe.def|dem|voc|def.short`.
* final `ێ`: indefinite, place or feminine vocative (`کچێ`) → two readings, `POSTP.E` first.
* use `analyze()` (all readings) rather than `best()` for disambiguation in context.

## Ordinal numerals

A cardinal numeral with `ەم` (after a consonant) or `یەم` (after a vowel) is an ordinal: `شەش` → `شەشەم`, `سێ` → `سێیەم`, `دە` → `دەیەم`, `نۆزدە` → `نۆزدەیەم`. The attributive form adds `ین`, which only an ordinal takes: `شەشەمین ساڵ`. The result is `ADJ` with `numtype=ord`, and the lemma is the form with `ەم`. The numeral must be in the function-word list or the lexicon, so `زەمین`, `شیرین` and `دەم` are not read as ordinals. An ordinal outranks an accidental reading: `دەیەم` is "tenth", not `دەیە` + `م` "my decade". The rule is the one in the reference grammars (Thackston, *Sorani Kurdish*); none of the audited articles describes it.

## Without a lexicon

`zimankit.analyze` and `zimankit.parse` build the analyser with no lexicon, so every stem is unknown. A few rules keep common words right anyway:

* **Place nouns in خانە and ستان** stay whole, with the parts shown: `قوتابخانە` is `قوتاب+خانە` (`STEM+PLACE`, `derivation=place`), and its lemma is the whole word. So is `نەخۆشخانەکە` = `نەخۆش+خانە+کە`, not `قوتابخ+ان+ە`. ستان counts only in words of 7 letters or more (`کوردستان`, `دارستان`), because shorter words in ستان are usually plurals or clitics (`دۆست+ان`). The other derivational endings (گا, گەر, وان, کار, دار) are too short to split safely without a lexicon.
* **Stems in ی** (`قوتابی`, `ماسی`, `چای`, `برسی`, `کوردی`, `کورسی`, `زەوی`, `ئاشتی`, `دیاری`) are never stem + ezafe or clitic ی: `قوتابی هات`. Their ezafe is written `یی` (`قوتابیی باش`). Words like `نەخۆشی` are left out because both readings are real ("illness", "his patient").
* **Common adjectives** (`باش`, `نوێ`, `گەورە`, `جوان`, `سوور`… about 40 words, `COMMON_ADJECTIVES`) get the word class `ADJ`.

<!-- nav:bottom -->
---
[← Central Kurdish: phonology and IPA (G2P)](08-ckb-phonology-ipa.md) · [⌂ Contents](00-index.md) · [Central Kurdish: verbs →](10-ckb-verbs.md)
<!-- nav:bottom -->
