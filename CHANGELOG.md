# Changelog

All notable changes to zimankit are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.8.0] - 2026-12-21

The lexicon is that of 0.7.1, and the lexicon bundle stays on the [0.7.1 release](https://github.com/kanilabs/zimankit/releases/tag/v0.7.1).

### Added

- **Kurmanji mistakes with a suggested fix.** `parse` returns `issues` and `correction`: the copula joined to its word or in the wrong form (*Navê min Rojdae.* → *Navê min Rojda ye.*, *dilêr ye* → *dilêr e*, *Ew başe.* → *Ew baş e.*), a missing copula, a copula that does not agree with the subject pronoun (*Ez baş e.* → *Ez baş im.*), and a verb that does not agree (*Min tu dîtim.* → *Min tu dîtî.*, *Ez te dibîne.* → *Ez te dibînim.*). The playground marks the word and offers the corrected sentence; `zimankit parse` prints them as `#` lines. New module `zimankit/skills_kmr/checks.py`; see [chapter 22](docs/22-sentence-structure.md#kurmanji-mistakes-and-their-fix).

- **A redesigned playground.** The sentence tool has a clearer input with a clear button and a Detect / Kurmanji / Sorani choice, 39 example sentences grouped by topic, each with its translation, and a badge that says which language was detected.
- **Diagram labels in three languages.** Buttons above the diagram show the relation and word class of each word in English, Kurmanji, Sorani or any combination, each in its own colour; English alone is the default. The exported image draws the same labels.
- **`relation_terms` and `pos_terms`** on each word of `parse`: the relation and word class in `en`, `kmr` and `ckb`, from the Kurdish grammars used by the project. A term with no source is left empty.

### Fixed

- **Kurmanji agreement:** a bare noun in the direct case is singular or plural (*Zarok li baxçe dilîzin.*, *Min sêv xwarin.* are no longer flagged).
- **Sorani agreement:** a coordinated subject is plural, so *من و تۆ دەچینە بازاڕ.* no longer gets an agreement note.
- **Kurmanji:** a preposition with a case or ezafe ending is a noun (*navê min* “my name”, not the adposition *nav*), and a final *me* / *ne* after a vowel in a sentence with no verb is the copula (*Ez mamoste me*).

## [0.7.2] - 2026-12-15

Documentation only: the toolkit and the lexicon are those of 0.7.1, and the lexicon bundle stays on the [0.7.1 release](https://github.com/kanilabs/zimankit/releases/tag/v0.7.1).

### Added

- **Rules for keeping the docs in step with the code** in [CONTRIBUTING.md](CONTRIBUTING.md#keeping-the-docs-in-step-with-the-code): which pages to update for each kind of change, and a docs step in the release list. `tests/test_docs.py` checks links and anchors, generated pages, counts, the command table, the layouts, and that the website's examples print what they show.
- `scripts/docs_nav.py` and `scripts/gen_regex_doc.py` take `--check`.
- **Chapter 22** describes the Sorani agreement warnings in the notes of `parse`.

### Fixed

- **Website**: 23 documentation chapters, not 22. The guide's command table has `--person-order` for `analyze`, and the guide lists the `bundle` stage, the F# example and the modules `syntax`, `dependency` and `conllu`.
- **Chapter 16**: the results of the current build were those of an earlier one (Sorani has 374 494 forms, not 329 190).
- **README**: IPA agreement for Sorani is 97.0 %, and the layout lists every module, here and in chapter 1.
- **Chapter 19** lists every test file and the current number of tests.
- Page contents in the chapters are rebuilt; a misplaced navigation bar is gone from the middle of chapter 9.

## [0.7.1] - 2026-12-13

Checked against *The Oxford Handbook of Kurdish Linguistics* (OUP 2026, open access).

### Added

- **Sorani existential person forms**: `نیم`, `نیت`, `نین`, `نیە`, `هەیت`, `هەین`, `هەن` are `VERB` with `existential=yes` and their person (Handbook ch. 3 §3.4.4.1). `هەم` is left out because it is also the conjunction هەم … هەم. They are the existential only standing alone: `هەنێک` stays *some* and `نیەکان` a noun, and the lexicon build does not take `هەین`, `هەن` or `نین` for infinitives.
- **Sorani verbs سەرکەوتن and هەڵکەوتن** in the core verb table: `سەرکەوتم`, `سەردەکەوین`, `هەڵکەوت`, `سەرکەوتوو` (Handbook ch. 11).
- **Kurmanji IPA for the dotted transcription letters**: `ṛ` is the trill /r/ (`keṛ` /kɛr/ *deaf* against `ker` /kɛɾ/), `ḷ` is /ɫ/, and `ṭ ṣ ẓ` are emphatic, `[tˤ sˤ zˤ]` in narrow mode (Handbook ch. 8). Before this change ṛ and the emphatics were dropped from the output.
- **Zazaki language-ID words** from Handbook ch. 6, Table 6.11, kept only where they are absent from the Kurmanji word list (`çita`, `çiçî`, `nye`, `cinî`, `hawt`, `jew`, `dewe`, continuative `wo`).
- **README: Kurdish and its varieties**, with the Handbook's speaker estimates for all six variety groups and what zimankit does with each, and the Handbook's Figure 1.1 map (CC BY 4.0, unmodified, with credit) in `assets/maps/`.
- **Dialect maps** from the Handbook (Figures 2.1, 3.1, 4.1, 6.1, 7.1; CC BY-NC-ND 4.0, unmodified, with credit) in `assets/maps/`: Kurmanji and Sorani in [chapter 1](docs/01-overview.md), Southern Kurdish, Laki and Zazaki in [chapter 5](docs/05-language-identification.md). Figures 5.1 and 9.1 and the chapter 15 maps are left out, because they are third-party material ([assets/maps](assets/maps/README.md)).
- **Sorani verb diagrams** from Handbook ch. 11 (Figures 11.1–11.3; CC BY-NC-ND 4.0) in `assets/figures/` and [chapter 10](docs/10-ckb-verbs.md): the bound morphemes, root-based trees for کردن, and the tense, aspect and mood paradigms.
- **Website: Kurdish and its varieties**, a home-page section with Figure 1.1, the six variety groups, what zimankit does with each, and links to the maps.
- **Rules for images** in [CONTRIBUTING.md](CONTRIBUTING.md#images-screenshots-and-figures): when to retake the screenshots, how to link images, and how to check and credit a figure. `tests/test_images.py` checks that every image the README, the docs and the site use exists, and that every map and figure has a credit.

### Fixed

- **Language ID**: Latin text written in scholarly transcription (ā ē ū ǰ ʕ ɛ …), which is how the Handbook prints Gorani, is now `und`. It used to be scored as Latin-script Sorani with confidence 1.0.
- **Docs example**: chapter 10 and the guide used `گرتمیان` for *they caught me* in agent-first order. The correct form is `گرتیانم`.
- **Chapter 5** said zimankit has no rules for Gorani-Hawrami and Zazaki. It now lists what `lid.py` covers for each variety.
- README counts: 374 494 Sorani forms, 507 034 Kurmanji forms, 650+ tests.
- **Screenshots** in `assets/brand/screenshots/` retaken from the current site.

## [0.7.0] - 2026-12-10

### Added

- **Sorani agent clitics in the parser**: before a past transitive verb, the clitic that closes the first phrase of the verb phrase is marked as the agent, with `clitic=agent`, its person in `enclitic`, and the gloss `A.1SG`, `A.3SG`…: `نان+م خوارد`, `کوڕەکە کتێبێکی نوێ+ی خوێندەوە`, `کتێب+ەکان+یان`, `هەڵ+م گرت`. An ezafe ی before it is only the ezafe (`STEM+INDEF+EZ`). A prepositional phrase before the object and an overt subject are skipped ([chapter 22](docs/22-sentence-structure.md)).
- **Sorani compound verbs** with کردن: a bare noun before the verb is `compound:lvc` (کاری لێکدراو): `کار دەکەم`, `کارم کرد`. `ئەو کارە دەکەم` keeps کارە as the object. Other light verbs take listed nouns: `هانی دا`, `گوێم دا`, `ئاگادار بووم`, `وێنەم گرت`, `جگەرەم کێشا`, `دوا خستن` (`نانم دا` stays an object). The noun part of a split verb (`بەکارم هێنا`, `دەستم پێ کرد`) is `compound:lvc`, and a preverb stays `compound:prt`. The label is UD's `compound:lvc`, as in the Darbest Sorani treebank.
- **Person-marker order setting** for the contested Sorani forms with two person markers on a past verb. With a 3rd person agent, sources disagree whether the object comes first (`گرتمی`, `گرتمیان`, `بردینیان`: he/they caught me, they took us) or the agent does (`گرتیم`, `گرتیانم`, `بردیانین`). `گرتمیان` is never *I caught them* (that is `گرتمن`). `analyze()`, `parse()` and `CkbAnalyzer` take `person_order="both"|"agent_last"|"agent_first"` (default `both`), and the CLI `analyze` and `parse` commands take `--person-order`. The playground has a menu for it in the Sentence tab and the analyze tool, remembered in the browser. Readings carry `order=…`, and glosses mark roles as `P.1SG+A.3SG`. Explained in the [guide](site/pages/guide.html#person-order), [chapter 10](docs/10-ckb-verbs.md#two-person-markers-on-one-verb) and [tutorial 22](docs/tutorials/ckb/3-advanced/22-clitic-placement.md#two-person-markers-on-one-verb-choose-your-order).
- **CoNLL-U output and UD split-clitic mode**: `parse --conllu` / `Parse.to_conllu()`, and `parse --split-clitics` / `to_conllu(split_clitics=True)`, which writes Sorani clitic pronouns and the enclitic copula as separate words in multiword tokens: `کتێبەکە + م` (`nmod:poss`), `نان + م خوارد` (`nsubj`), `لێ + م` (`obl` with `case`), `ماڵەوە + یە` (`cop`), `دەبینم + ت` (`obj`). The agent clitic of a past verb is split too (`خوارد + م`, `گرتم + ی`). Object and present-tense endings stay inflection ([chapter 22](docs/22-sentence-structure.md#conll-u-and-split-clitics)).
- **Agent clitic: pronoun or agreement (your choice)**: `--agent-clitic pronoun|agreement` / `to_conllu(split_clitics=True, agent_clitic=…)`. `pronoun` (default; *Kurdî polî 9*: the clitic refers back to the agent) splits it, and beside a free subject (من نانم خوارد) the free word is `nsubj` and the clitic `expl`, so a verb never has two subjects. `agreement` (Wirya Omer Amin, *Rêzmanî kar*; *Pitokekanî zimanewanî*) keeps it on its host like the endings of هاتم ([chapter 22](docs/22-sentence-structure.md#the-agent-clitic-pronoun-or-agreement), tutorial 22, the guide).
- **Playground CoNLL-U panel**: the sentence playground shows the parse as CoNLL-U, with the split-clitic option, the agent-clitic menu and a `.conllu` download.
- **Person-marker order `agent_last_3sg`**, after Wirya Omer Amin (رێزمانی کار, pp. 22–23): the agent comes last only when it is 3rd person singular (`گرتمی`, `ناسینی` *he knew us*, `گرتیتی` *he caught you*); a 3rd person plural agent comes first (`گرتیانم`); the object is always an ending (م یت ین ن). CLI `--person-order agent_last_3sg` and a new entry in the playground menu.
- **Sorani object ending ن after a 3rd person agent**: `نارد+ن+ی` *he sent you (pl) / them*. It is spelled like the verbal noun plus ezafe (ناردنی پەیام): `parse()` picks the verb at the end of a clause and the verbal noun before a noun. The glide is restored before ین/یت: `ناسی+ین+ی` is written `ناسینی`.
- **Kurmanji adjectives without a lexicon**: about 50 common adjectives give `ADJ` and `amod` after the ezafe (`darê mezin`, `pirtûka nû`, `Mirovê baş hat`).
- **Kurmanji Badini ezafe** -î on masculine nouns (`darî mezin`, `kurî baş`), beside standard -ê. The oblique reading is kept (`Kurî ez dîtim`).
- **Sorani informal spellings**: the copula ە after a stem in ی without the glide (`کوردیە` for `کوردییە`, ranked below the standard form, `spelling=informal`; only right on a known ی-word, so `بارزانیە` is not `بار+زانی+ە` and `سۆزانیە` is `سۆزانی+ە`, not `سۆز+ان+ی+ە`), and the ezafe written once after a stem in ی before a known adjective (`قوتابی باش` for `قوتابیی باش`, `amod`).
- **Sorani agent-first forms on stems in ی**: `بینییانین` and `بینیانین` (one ی written for two) are *they saw us*, and `بینیانم` is *they saw me*.
- **Sorani adjective copula** endings ن, ین, یت on common adjectives: `باشن`, `باشین`, `گەورەیت`.
- **Sorani adjectives without a lexicon**: about 40 common adjectives and the degree endings -تر/-ترین give `ADJ` and `amod` after the ezafe (`پیاوێکی باش`, `کتێبێکی گەورەتر`). Other words stay `nmod`, so `پیاوێکی هەولێر` is not read as an adjective.

### Fixed

- Website: the person-order menu no longer makes the playground scroll sideways on phones.
- **Sorani past-verb objects**: a plural clitic (مان تان یان) is no longer read as the object of a past verb: `گرتمیان` is not *I caught them* (that is `گرتمن`), and `گرتتانی`, `گرتمانی` are not analysed (*he caught you (pl)* is `گرتنی`). `گرتتی` for `گرتیتی` is kept as `spelling=informal`. Both Wirya Omer Amin and the native-speaker review give this rule.
- **Sorani place nouns** in خانە and ستان stay whole: `قوتابخانە` was `قوتابخ+انە` (plural); it is now `قوتاب+خانە` (`STEM+PLACE`), with the whole word as its lemma. Also `نەخۆشخانەکە`, `کتێبخانە`, `کارخانە`, `کوردستان` ([chapter 9](docs/09-ckb-morphology.md#without-a-lexicon)).
- **Sorani demonstratives** in ە: `ئەمانە باشن.` read ئەمانە as a verb (lemma مان) through the goal-ە rule. Function words are now skipped, so ئەمانە is `PRON nsubj` and باشن is the `ADJ` root.
- **Sorani parser cache**: `parse()` built a new analyser on every call.
- **Sorani plural + possessor**: `دۆستانتان` was `دۆ+ستان+تان` (a place noun); the place ending now needs a stem of three letters, and plural ان before a possessor clitic ranks first: `دۆست+ان+تان`, `ژن+ان+مان`, but not on a stem whose own ان is part of the word (`گوزەران+یان`, `وەرگێڕان+یان`, `تاڵان+یان`) or on a pronoun (`خۆمان+مان`). The copula ن after an adjective takes no preposition: `بەتاڵن` is not `بە+تاڵ+ن`.
- **Sorani stems in ی** (`قوتابی`, `ماسی`, `چای`…) are no longer split as stem + ezafe: `قوتابی هات`.
- **Sorani ezafe reading before a verb**: a word is not given the ezafe because the next word could also be read as a noun (`قوتابی هات`).
- **Sorani subject person**: a noun is not the subject of a first or second person verb (`ئەو کارە دەکەم`).
- **Website**: a word with an agent clitic links to the ergativity and clitic-placement lessons rather than possessives, and compound verb parts link to the compound verb lesson.

## [0.6.0] - 2026-12-10

Checked against a corpus of Kurdish grammar PDFs (textbooks, reference grammars and spelling guides) converted to text with KurdPDF 0.3.0, with Tesseract OCR for the scanned ones. KurdPDF 0.3.0 also made the books in legacy fonts and those with shifted glyphs readable, and they were checked too. The sources are listed in [chapter 21](docs/21-references.md#grammar-pdfs-checked-in-the-060-audit).

### Added

- **Kurmanji past subjunctive** (`tense="perfect_subj"`): `bihatibim`, `biçûbim`, `hatibim`, `nehatibim`. Verbs with a preverb drop bi- ([chapter 14](docs/14-kmr-verbs-ergativity.md)).
- **Kurmanji negative perfects**: `nehatiye`, `nehatibû`.
- **Central Kurdish verbs** from Wirya Omer Amin's tables: هەڵستان, پشکووتن, چێشتن, کرۆشتن, لێستن, هەڵکردن, هەڵکشان.
- **Kurmanji function words**: `gelo` (question particle), and the 2sg copula `î`/`yî` written apart ("Tu ji ku derê yî?", "Tu Zozan î", *Hînker 1* pp. 6, 14).
- **Kurmanji pronoun + future ê** written as one word: `ezê`, `tuyê`, `ewê`, `emê`, `hûnê` ("Ezê biçim deştê", Ibrahim Osman p. 102). These were read as oblique pronouns.
- **Kurmanji verb** `standin` (to take, to buy): `bistînim` is `bi-` + `stîn` + `-im`, not `b-` + `istîn` of the variant `istandin`.
- Tested on Python 3.14; the GitHub Actions are on their current major versions.

### Fixed

- **Kurmanji 2sg present perfect** is `tu hatiye`, the same as 3sg, not `hatiyî` (Thackston; *Hînker 2* p. 54). After a stem in û, `çûyiye` is also given.
- **Kurmanji derivations** `-geh`, `-xane` and `-ane` are analysed: `mêrane` is an adverb, `xwendingeh` a place noun. A listed derived word stays whole (`pirtûkxane+ya`, not `pirtûk+xane+ya`), and `-tir`/`-tirîn` make adjectives.
- **Kurmanji alignment**:
  - With a ku clause, the verb is now looked for in the main clause first.
  - A past transitive verb followed by ku that agrees with the agent is accepted, with a note (Thackston §18.5).
  - A second oblique pronoun where a direct one is expected (`min te dît` → `tu`) gets a note.
  - Person agreement accepts every reading of an ambiguous verb form.
  - A name or noun the lexicon does not know, in the oblique (`Nermînê`, `Mirovî`), is the agent of a past transitive verb before another argument: "Nermînê pirtûk xwend" (Rojava *Ziman 6*, p. 122).
  - The dependency parser follows the ergativity check: in "Nermînê pirtûk xwend" and "Min cil şûştin" the agent is `nsubj` and the object `obj`.
- **Language detection**: text with no letters goes by its digits, so `١٢٪` is normalised as Central Kurdish.
- **Central Kurdish**:
  - هەڵسان has the stems سا/س with the preverb هەڵ.
  - A verb row keeps its declared preverb when the base verb is not listed.
  - `مامۆستایەکە` is read with the definite یەکە rather than یەک + ە, also when corpora list the ezafe form (`نامەی`) as a word: `نامەیەکە` is `نامە+یەکە`.
  - Verbs built on a core verb with a preverb keep it: `هەڵسانەوە` is intransitive, like `هەڵسان`, and `لێوەرگرتن` is `لێوەر` + `گرتن`.
- **Lexicon build**: perfect forms of Kurmanji verbs are tagged 3sg (the 2sg reading is still given by the analyser), and negative perfects (`nekiriye`, `negirtibûn`) now have their verb as the lemma.
- **Central Kurdish lexicon**: an indefinite listed as a headword by the bilingual lists (`کتێبێک`, `وتارێک`) is filed under its noun (`کتێب`), so about 200 such lemmas are gone. Lexicalised words such as `کاتێک`, `کەمێک` and `ژیژێک` stay whole.

## [0.5.1] - 2026-11-21

No changes to the library. This release is published from GitHub Actions through PyPI Trusted Publishing on the kanilabs/zimankit repository, so its files carry provenance attestations again (0.5.0 was uploaded without them).

### Added

- `uv.lock` is committed.

## [0.5.0] - 2026-11-20

Checked against the Sorani grammar sources collected from the rezmanikurdi blog, Hashemi's grammar and ڕێنووس pages, and the Kurdish Academy spelling pamphlet; the sources are listed in [chapter 21](docs/21-references.md).

### Added

- **Central Kurdish vocative**: feminine `کچێ` and plural `کچینە`, `کوڕینە` are recognised (`vocative=f`, `vocative=pl`), as in Hashemi's punctuation page and the ڕێنووس و خاڵبەندی handbook. They are not generated and never add a form to the build ([chapter 9](docs/09-ckb-morphology.md)).

### Changed

- **Central Kurdish spacing**: verbs with the preverb دەر are written apart in every tense, as in Hashemi's grammar: `دەر دەچم`, `دەر چووم`, `دەر کەوت`. Solid `دەردەچم` is still read ([chapter 23](docs/23-ckb-written-standard.md#where-the-sources-disagree)).
- **Links**: repository and website links now point to the kanilabs organisation (<https://github.com/kanilabs/zimankit>).

### Fixed

- **Central Kurdish plurals of ە-final nouns**: `مەسەلان` and `پەنجەران` are now read as `مەسەلە` and `پەنجەرە` with the plural ان, even when the shorter stem (`پەنجەر`) is also listed. The commoner word wins, so `شاران` stays `شار`, and a verb reading wins, so `نامان` stays a verb. These plurals are still not generated.
- **Central Kurdish spelling checks**: `validate_word` names the standard spelling for `ژییان` (`ژیان`), `ئەلفوبێ` (`ئەلفبێ`) and solid hundreds such as `حەوتسەد` (`حەوت سەد`, warning only). Given a lexicon (`validate_word(word, known)`), it also flags a ی-final word that lost its ی before the copula: `سپیە` → `سپییە`. The builder lists such forms as variants when both spellings are attested.

## [0.4.0] - 2026-11-09

Checked against the Kurdish NLP literature and the KLPT test data; every source is listed in [chapter 21](docs/21-references.md#articles-used-in-the-literature-audit). Some Central Kurdish words now get a verb or ordinal reading where they had a noun reading before, so results differ from 0.3.1.

### Added

- **Central Kurdish verbs**: forms with ئە for دە, the particle ەوە (also the regional ەوانێ and ەو), the directional ە and تە, the conditional ایە, ب before the past subjunctive, the additive یش/ش inside the verb, and object endings on the perfect and past perfect. 1,614 words of the built word list (97,495 tokens) are now read as verbs ([chapter 10](docs/10-ckb-verbs.md#elements-stripped-before-lookup)).
- **Central Kurdish ordinals**: شەشەم, سێیەم, شەشەمین → ADJ with numtype=ord.
- **Northern Kurdish**: present stems in -êr for -art verbs (jimartin, hejmartin, spartin, hinartin, veşartin added to the core list), the imperative bêje, and -tir after t (pêwistir).
- **Documentation**: Central Kurdish regional variation ([chapter 23](docs/23-ckb-written-standard.md#regional-variation)), other Kurdish varieties in language identification, and a reference for each article used.

### Fixed

- **Normaliser**: decodes `&zwnj;`, `&#8204;`, `&nbsp;` and the other references for invisible characters.

## [0.3.1] - 2026-11-01

### Added

- **Kaggle upload**: `scripts/publish_kaggle.py` publishes a new dataset version with a bar for the whole upload and one for the current file. If it stops for any reason, running it again continues from the last byte received, even after a reboot.

### Fixed

- **"Brother" is `bira`**: Central Kurdish `برا` stays `bira`, and Kurmanji `bra`, `brayê` and `brayên` are reported as non-standard and no longer enter the lexicon.

## [0.3.0] - 2026-11-01

Central Kurdish is corrected against the written standard and the grammar sources. Spelling, transliteration, IPA, lemmas and word classes all change for some Central Kurdish words, so results will differ from 0.2.0: rebuild anything that stores them. Kurmanji is not affected.

### Fixed

Central Kurdish, checked against the written-standard and grammar sources in [chapter 23](docs/23-ckb-written-standard.md):

- **Normaliser**: keeps `ییی` (`سنەییی`) and `ڵڵ` (`ئەڵڵا`), and no longer merges `ر` with `ڕ` or `ل` with `ڵ`. It removes the ZWNJ in `سپی‌یە` and splits a ZWNJ-attached `و`.
- **Transliteration and IPA**: no second unwritten vowel in words like `منداڵ` (`mindall`, was `minidall`) and `کردووە` (`kirdûwe`); `ستران` is `stran`; a lone `چ` is `çi`. This also changes the `ipa` and `translit` columns of the lexicon when it is rebuilt.
- **`-ەوە` verbs**: no three-`و` forms (`چووەوە`, was `چوووە`); the perfect has `ت` (`خوێندووەتەوە`); `دۆزییەوە`.
- **Missing tenses**: negative perfects (`نەکردووە`, `نەهاتبوو`), the written long perfect (`هاتوومە`, with `هاتووم` as a variant), the past subjunctive (`خواردبا`, `خواردبێت`, `خواردبووبا`) and the full passive (`بکرێت`, `نەکرا`, `دەکرا`, `کرابوو`, `کرابا`). Reference pages show them, and the lexicon now reads very common forms such as `بکرێت` and `نەبووە` as verbs.
- **Nouns and function words**: final ە/یە (`مامۆستایە`, `ماڵدایە`), `ماڵدام`, indefinite `چرایێک`, `کەسانێک`, `کوڕێ`, plural `-گەل`, `سنەیی`, `ڕەشایی`, prefixes `بێ` `نا` `هاو`, compounds (`گوڵ+ە+گەنم`), and `پێ` `لێ` `تێ` as adpositions rather than nouns.
- **Documentation**: 37 sounds and the bizroke as a real vowel, the ezafe after ی and یی, vocatives, collective nouns, and Kurdish grammar terms in the glossary and in chapter 9.
- **Small forms**: the negative participle `نەهاتوو`, and `masîy` for `ماسیی`.
- **Spacing on tutorial pages and in lessons**: `standard_spelling` gives the split form (`هەڵم گرت`, `دەست پێ دەکەم`, `دەستم پێ کرد`), shown first with the solid form in small type. The course teaches the spacing standard and the clitic rules, including five jobs of the clitics, compound numbers and a write/not table.
- **Sorani clauses**: a verb after a subordinator is no longer the main verb, with the new relations `advcl`, `ccomp` and `acl:relcl`. Also `nsubj:pass`, a subject pronoun found by its person (`نان من دەخۆم`), `ئەو دەرگایە` with lemma `دەرگا`, and the terms `نیهاد` and `جێگری بکەر`.
- **Sorani agreement warnings** in the parser's `notes`: `من نان خوارد`, `هاتمان`, `من دەچیت`, and a usage note for `پیاوەکە دەچن`.
- **Verb list and guesser**: more core verbs (`خواستن`, `گواستن`, `سەندن`, `دڕان`, `دانان` and others), no false `وتن` splits (`پاڵاوتن`), and intransitive `ا` → `ێ` (`دەدڕێت`).
- **Imperatives**: `بچۆ` with `بڕۆ` also accepted, `بێ`, `نایێم`, and `ویستن` has a rare imperative and passive.
- **Recognised, never shown first**: `دەکا`, `دەڵێ`, `دەمەوێ`, `دەژێت`, `هاتۆتەوە`, `بکەرەوە`, `گرترا`, `ئەچم`, `بینیووە`, `گەڕاونەوە`, `دۆزیەوە`.
- **Nouns**: `ماسێکە`, `پەنجەران`, adverbs of manner (`بەخێرایی`), more suffixes (`-گەر`, `-زانی`), and `برا` reads as "brother". `مامۆستایان` returns both its readings.
- **Spelling variants**: `STANDARD_OVERRIDES` for spellings where frequency prefers the non-standard form (`وەکو`, `بەرامبەر`, `نیە`).
- **Agent clitic position**: on a preverb or compound verb it sits on the first part in every tense (`هەڵمنەگرت`, `هەڵمدەگرت`, `هەڵمگرتووە`). The older shapes stay recognised as a variant.
- **Split verbs**: `FormIndex.lookup_split` and the sentence parser read `هەڵم گرت`, `ڕای گەیاند` and `دەستم پێ کرد` as one verb. New relation `compound:prt`.
- **Object clitics**: `دەتبینم`, `هەڵیدەگرم`, `بمگرە`, `بینیمیت`, `گرتمی`, and `بۆمی` with two clitics.
- **Preverbs**: the full list of simple and complex preverbs.
- **Lexicon builder**: a core verb reading now beats a dictionary entry with no word class, so `کردووە`, `هاتووە` and `داوە` are verbs rather than nouns with broken lemmas. A word with a known remainder after `بێ`, `نا` or `هاو` is accepted.
- **Sentence structure**: bare adpositions (`پێی وت`), `من لە ماڵدام`, `تۆ زیرەکیت`, and definite adjective phrases (`پیاوە باشەکە هات`).
- **Preverb verbs**: `ب` is generated after the preverb (`هەڵبگرم`, `دابنیشە`), with the bare form as a variant. `ڕاکردن` takes the agent clitics.
- **Nouns in `وو`**: `خانووەکە`, `خانووێک`, `خانووان`.
- **Sentence structure**: in `نانم خوارد` the clitic host is the object, not the subject.
- **Sentences and tokens**: one-letter abbreviations do not end a sentence, closing quotes stay with their sentence, and a lone `ـ` is punctuation.

### Changed

- **`validate_word`** also reports the spelling standard (`ووشە`, `چو`, `ڵات`). The new `structural_problems` is what the wordlist builder rejects on, so common non-standard forms stay recognised.

### Added

- **Documentation**: [chapter 23, the Central Kurdish written standard](docs/23-ckb-written-standard.md): the rules, what zimankit implements of them, where the authorities disagree and what is still open.
- **Lexicon bundle**: `run_pipeline.py --stages bundle` packs the published lexicon into one reproducible file, `zimankit-lexicon-<version>.tar.zst`, for tools that build on it. It holds the words and lemmas as Parquet, the spelling variants, the grammar rules, the data card and the licence notice, and is attached to the GitHub release.

## [0.2.0] - 2026-10-31

### Added

- **Sentence structure**: `zimankit parse` and `zimankit.parse()` give the head and relation of each word (Universal Dependencies labels) with a plain-language explanation, using rules over the morphology. They cover subject and object by case and alignment (Kurmanji) or order (Sorani), adpositions, ezafe, determiners, coordination and the copula. Complex sentences get an approximate structure.
- **Sentence diagram in the playground**: coloured arrows between the words of a Sorani or Kurmanji sentence. Click a word, an arrow or a colour to see its role, position, form and what depends on it.
- **Documentation**: [chapter 22, Sentence structure](docs/22-sentence-structure.md), new glossary entries, the `kurdish-sentence-structure` agent skill, and the guide's `parse` section.
- **Diagram colours and export**: choose a colour for each relation or a preset (high contrast, colour-blind safe, single colour), with a warning for colours that are hard to read. Export the diagram as PNG, JPG, SVG or PDF in standard social media sizes at up to 3× resolution, with a header, footer and colour key, in light or dark.
- **Playground tools**: a view made for each tool, with result tables, verb grids by tense and person, before-and-after comparisons, readable JSON, and copy and download as JSON or CSV. Each tool and each word in the diagram links to the matching tutorial and documentation chapter.
- **Fonts**: Manrope for Latin text and Sahel for Kurdish in the Arabic-based script, with Estedad and Vazirmatn as choices for the reader. All are hosted with the site and contain every Kurdish letter.
- **PyPI**: `pip install zimankit`. Each version tag publishes the wheel and sdist through Trusted Publishing, and CI checks the package metadata on every push.
- **Website**: a full redesign. A clean white look with shadcn/ui-style tokens and Lucide icons, in light by default with an optional dark theme. Every page works from phone to desktop, with a mobile menu, collapsible contents, copy buttons, and a word table beside the sentence diagram. The sentence diagram is on the home page, with new screenshots in `assets/brand/screenshots/`.

### Changed

- **Brand kit**: the logo files, wordmarks, icons, social cards, ads, print files and the Kaggle cover are regenerated in the new design: white and black grounds, Manrope and Sahel, and the flag band with the flag's sun in its middle.
- **Install**: `pip install zimankit` is now the main way to install.

### Fixed

- A package classifier that PyPI does not accept is removed, and the README's links and images now work on the PyPI page.

## [0.1.0] - 2026-10-29

The first release.

### Added

- **Skills for Central Kurdish (Sorani, `ckb`) and Northern Kurdish (Kurmanji, `kmr`)**: orthographic normalisation and validation, tokenisation, language identification (with Zazaki, Gorani and the neighbouring languages), IPA / grapheme-to-phoneme with syllabification, transliteration (Sorani Arabic → Latin, Kurmanji Latin → Arabic), morphological analysis, full verb paradigms and split-ergativity checking for Kurmanji.
- **Python API** (`from zimankit import analyze, normalize, to_ipa, identify`) and the **`zimankit` command** (`normalize`, `tokenize`, `lid`, `ipa`, `translit`, `analyze`, `conjugate`, `ergativity`, `validate`, `rules`, `--version`). The skills need only the standard library.
- **Wordlist pipeline** (`run_pipeline.py`): reads `.mdx` dictionaries, `.zim` wiki dumps and plain-text corpora, and builds clean wordlists, lemma tables, variant maps and grammar-rule JSON.
- **Kaggle export**: one row per word with 59 flat columns, as CSV, Parquet and SQLite, with a data card and cover.
- **Documentation**: 21 developer chapters and two complete tutorials, Sorani and Kurmanji, with 23 lessons each. Their tables are generated by zimankit and checked by the tests.
- **Brand**: the logo, a deq tree-of-life sign with the sun of the flag of Kurdistan, and its story. A generated kit of logo, icon, wordmark, social, ad and print files is in `assets/brand/`.
- **Releases**: wheel, sdist, a Debian package and source archives, built by `scripts/build_release.sh` and published by GitHub Actions when a version tag is pushed. Continuous integration runs the tests on Python 3.11 to 3.13.
- **Website**: <https://kanilabs.github.io/zimankit/> has the guide, the story of the logo, the brand kit and a live playground that runs zimankit in the browser.

[Unreleased]: https://github.com/kanilabs/zimankit/compare/v0.8.0...develop
[0.8.0]: https://github.com/kanilabs/zimankit/compare/v0.7.2...v0.8.0
[0.7.2]: https://github.com/kanilabs/zimankit/compare/v0.7.1...v0.7.2
[0.7.1]: https://github.com/kanilabs/zimankit/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/kanilabs/zimankit/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/kanilabs/zimankit/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/kanilabs/zimankit/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/kanilabs/zimankit/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/kanilabs/zimankit/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/kanilabs/zimankit/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/kanilabs/zimankit/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/kanilabs/zimankit/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/kanilabs/zimankit/releases/tag/v0.1.0
