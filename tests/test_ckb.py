import pytest

from zimankit.shared_utils.schema import SimpleLexicon
from zimankit.skills_ckb import verbs
from zimankit.skills_ckb.morphology import CkbAnalyzer, split_definite, split_enclitic
from zimankit.skills_ckb.orthography import normalize, normalize_word, spelling_variants, validate_word
from zimankit.skills_ckb.phonology_ipa import syllables, to_ipa, to_latin


@pytest.mark.parametrize("raw, expected", [
    ("كتێب", "کتێب"),                       # Arabic kaf
    ("ھەموو", "هەموو"),                     # heh doachashmee
    ("به‌ڕێوه‌به‌ر", "بەڕێوەبەر"),          # legacy heh+ZWNJ
    ("رۆژ", "ڕۆژ"),                          # initial r
    ("سەەر", "سەر"),                         # doubled ae
    ("کتێب​ەکە", "کتێبەکە"),           # zero-width space after non-joining? ب joins -> ZWNJ kept? see below
])
def test_normalize_word(raw, expected):
    got = normalize_word(raw)
    assert got.replace("‌", "") == expected


def test_digits_and_punctuation():
    assert normalize("ساڵی 2015, باشە?") == "ساڵی ٢٠١٥، باشە؟"


def test_validate():
    assert validate_word("کتێب") == []
    assert "arabic-only letter" in validate_word("صەبر")
    assert any("initial" in p for p in validate_word("رۆژ"))


@pytest.mark.parametrize("word, ipa", [
    ("کوردستان", "kuɾd(ɯ)staːn"), ("بردن", "b(ɯ)ɾd(ɯ)n"), ("خواردن", "xwaːɾd(ɯ)n"),
    ("هاتووە", "haːtuːwæ"), ("ئنجا", "ʔ(ɯ)ndʒaː"), ("ڕۆژ", "roːʒ"), ("چای", "tʃaːj"), ("و", "u"),
])
def test_ipa(word, ipa):
    assert to_ipa(word) == ipa


def test_latin_and_syllables():
    assert to_latin("کوردستان") == "kurdistan"
    assert to_latin("هەڵبژاردن") == "hellbijardin"
    assert syllables("کتێبەکەم") == ["kɯ", "teː", "bæ", "kæm"]


def test_verbs_paradigm():
    idx = verbs.default_index()
    assert idx.lookup("دەکەم")[0].lemma == "کردن"
    assert any(f.features.get("alignment") == "ergative" for f in idx.lookup("کردم"))
    assert idx.lookup("هەڵدەگرم")[0].lemma == "هەڵگرتن"
    assert idx.lookup("دێت")[0].lemma == "هاتن"


def test_analyzer_with_lexicon():
    lex = SimpleLexicon()
    for w in ("ماڵ", "ماسی", "دەرگا"):
        lex.add(w, "NOUN")
    an = CkbAnalyzer(lex)
    a = an.best("لەماڵەکانمانیشدا")
    assert a.segmentation == "لە+ماڵ+ەکان+مان+یش+دا"
    assert an.best("ماسییەکە").lemma == "ماسی"
    assert an.best("دەرگاکە").segmentation == "دەرگا+کە"


def test_helpers():
    assert split_enclitic("کتێبەکەم") == ("کتێبەکە", "م")
    assert split_definite("پیاوەکە") == ("پیاو", "ەکە")
    assert "گوڵ" in spelling_variants("گول")


@pytest.mark.parametrize("form, lemma, feature", [
    ("کردووە", "کردن", ("agent", "external")),        # agent clitic on an earlier word
    ("بووە", "بوون", ("tense", "present_perfect")),   # no extra و after a وو stem
    ("ڕایگەیاند", "ڕاگەیاندن", ("agent", "3sg")),     # clitic after the preverb
    ("دەردەکەوێت", "دەرکەوتن", ("person", "3sg")),    # کەو ends in a glide, not a vowel
    ("بەکاربهێنێت", "بەکارهێنان", ("mood", "subjunctive")),  # light verb keeps ب
    ("دەبێتە", "بوون", ("goal", "yes")),               # directional -ە
    ("نەیەم", "هاتن", ("polarity", "neg")),            # irregular negative subjunctive
])
def test_verb_regressions(form, lemma, feature):
    from zimankit.skills_ckb.morphology import CkbAnalyzer

    a = CkbAnalyzer().best(form)
    assert a.lemma == lemma and a.features.get(feature[0]) == feature[1]


def test_verbal_noun_is_noun():
    lex = SimpleLexicon()
    lex.add("نووسین", "VERB")
    a = CkbAnalyzer(lex).best("نووسینەکە")
    assert a.lemma == "نووسین" and a.pos == "NOUN"


def test_final_cluster_repair():
    assert to_ipa("نەمکرد") == "næmk(ɯ)ɾd"


def test_plural_person_syncretism():
    """2pl and 3pl share ـن in set 1: one reading listing both persons, not an arbitrary pick."""
    idx = verbs.default_index()
    readings = [f.features for f in idx.lookup("دەکەن") if f.lemma == "کردن"]
    assert [r["person"] for r in readings] == ["2pl|3pl"]
    assert {f.features.get("person") for f in idx.lookup("دەکەین")} == {"1pl"}


@pytest.mark.parametrize("stem", ["پیاو", "کتێب", "دەرگا", "ماسی", "خانە", "مامۆستا", "خانوو"])
def test_decline_round_trip(stem):
    """Every generated nominal form is analysed back to its stem."""
    from zimankit.skills_ckb.morphology import decline

    lex = SimpleLexicon()
    lex.add(stem, "NOUN")
    an = CkbAnalyzer(lex)
    for cell, form in decline(stem):
        if form is None or cell in ("bare", "dem"):
            continue
        assert any(a.lemma == stem for a in an.analyze(form)[:3]), (cell, form)


@pytest.mark.parametrize("inf, form, feature", [
    ("هاتن", "مەیە", ("polarity", "neg")),
    ("ویستن", "دەمەوێت", ("person", "1sg")),
    ("گوتن", "گوترا", ("voice", "passive")),
    ("ناردن", "نێردرا", ("voice", "passive")),
    # Wirya Omer Amin, Rêzmanî kar: p.41 (لێسترا / دەلێسترێ), p.15 (present stems)
    ("لێستن", "لێسترا", ("voice", "passive")),
    ("لێستن", "دەلێسترێ", ("voice", "passive")),
    ("هەڵستان", "هەڵدەستێ", ("person", "3sg")),   # also Masoud Muhammad, Zarawesazî
    ("هەڵسان", "هەڵدەسێ", ("person", "3sg")),     # (هەڵ)ستان, present ست / س
    ("پشکووتن", "دەپشکوێ", ("person", "3sg")),
    ("چێشتن", "دەچێژێ", ("person", "3sg")),
    ("کرۆشتن", "دەکرۆژێ", ("person", "3sg")),
    ("هەڵکردن", "هەڵمکرد", ("agent", "1sg")),      # Rênûsî kurdî p.14 lists هەڵکردن
])
def test_verb_fixes(inf, form, feature):
    idx = verbs.default_index()
    assert any(f.lemma == inf and f.features.get(feature[0]) == feature[1] for f in idx.lookup(form))
    assert not idx.lookup("دەوێم") and not idx.lookup("ڵرا")


def test_normalize_word_start_after_foreign_letter():
    """A non-Kurdish letter inside a word is not a word boundary (no ئ inserted after ث)."""
    assert normalize("ثەورە") == "ثەورە"
    assert normalize("اسپ") == "ئاسپ"
    assert normalize("ئەو رۆژە") == "ئەو ڕۆژە"


@pytest.mark.parametrize("word", ["سنەییی", "ڕەشایییەکە", "ئەڵڵا"])
def test_normalize_keeps_valid_doubles(word):
    assert normalize_word(word) == word


def test_normalize_zwnj_and_conjunction():
    assert normalize_word("سپی‌یە") == "سپییە"
    assert normalize("من‌و تۆ") == "من و تۆ"


@pytest.mark.parametrize("word", ["ووشە", "چو", "وەکو", "ڵات", "سپی‌یە"])
def test_validate_reports_the_standard_but_builder_check_does_not(word):
    from zimankit.skills_ckb.orthography import structural_problems

    assert validate_word(word)
    assert not structural_problems(word)


@pytest.mark.parametrize("word, standard", [("ژییان", "ژیان"), ("ئەلفوبێ", "ئەلفبێ"), ("حەوتسەد", "حەوت سەد")])
def test_validate_names_the_standard_spelling(word, standard):
    assert f"the standard spelling is {standard}" in validate_word(word)


def test_validate_single_y_before_copula_needs_a_lexicon():
    known = {"سپی", "کوردی", "مامۆستا", "قسە"}
    assert "the standard spelling is سپییە" in validate_word("سپیە", known)
    assert "the standard spelling is کوردییە" in validate_word("کوردیە", known)
    for word in ("سپییە", "مامۆستایە", "قسەیە", "سوریە"):
        assert validate_word(word, known) == [], word
    assert validate_word("سپیە") == []  # no lexicon, no guess
    assert validate_word("سپیە", known | {"سپیە"}) == []  # a listed word stays


@pytest.mark.parametrize("word", ["چوو", "ئاو", "لێو", "شیو", "تۆو", "نییە", "کۆتایی", "تو"])
def test_validate_accepts_standard_spellings(word):
    assert validate_word(word) == []


@pytest.mark.parametrize("word, latin", [
    ("منداڵ", "mindall"), ("کردووە", "kirdûwe"), ("ورمێیی", "wirmêyî"), ("ستران", "stran"), ("چ", "çi"),
    ("بردن", "birdin"), ("کردنەوە", "kirdinewe"),
])
def test_one_unwritten_vowel_per_cluster(word, latin):
    assert to_latin(word) == latin


@pytest.mark.parametrize("form, lemma", [
    ("چووەوە", "چوونەوە"), ("کردبووەوە", "کردنەوە"), ("کردووەتەوە", "کردنەوە"), ("خوێندووەتەوە", "خوێندنەوە"),
    ("چووینەتەوە", "چوونەوە"), ("دۆزییەوە", "دۆزینەوە"), ("هەڵبگرم", "هەڵگرتن"), ("هەڵگرم", "هەڵگرتن"),
    ("دابنیشە", "دانیشتن"), ("ڕامکرد", "ڕاکردن"), ("نووسیی", "نووسین"), ("پرسییان", "پرسین"), ("فڕییت", "فڕین"),
    ("دەخوێنرێت", "خوێندن"), ("دەکڕدرێت", "کڕین"), ("دەنێردرێت", "ناردن"),
])
def test_forms_printed_in_the_grammars(form, lemma):
    assert lemma in {f.lemma for f in verbs.default_index().lookup(form)}


@pytest.mark.parametrize("form", ["چوووە", "کردبوووە", "کردوووە"])
def test_three_waw_forms_are_gone(form):
    assert not verbs.default_index().lookup(form)


def test_ewe_perfect_needs_te():
    assert not [f for f in verbs.default_index().lookup("خوێندووەوە") if f.features.get("tense") == "present_perfect"]


def test_no_passive_for_rakirdin():
    assert not [f for f in verbs.default_index().lookup("ڕاکرا") if f.lemma == "ڕاکردن"]


def test_nouns_in_uu_take_consonant_endings():
    from zimankit.skills_ckb.morphology import decline

    cells = dict(decline("خانوو"))
    assert (cells["def.sg"], cells["def.pl"], cells["ind.sg"], cells["pl"], cells["ezafe"]) == ("خانووەکە", "خانووەکان", "خانووێک", "خانووان", "خانووی")


def test_guessed_vowel_stems_get_no_past_subjunctive():
    guessed = verbs.Verb("کون", "کو", "کە", False, "", "", "guess")
    assert "کوبا" not in {f.form for f in verbs.conjugate(guessed)}
    assert not [f for f in verbs.conjugate(verbs.Verb("یان", "یا", "", True, "", "", "guess")) if f.features.get("voice") == "passive"]


@pytest.mark.parametrize("form, lemma, features", [
    ("نەهاتووە", "هاتن", {"tense": "present_perfect", "polarity": "neg"}),
    ("نەهاتبوو", "هاتن", {"tense": "past_perfect", "polarity": "neg"}),
    ("نەکردووە", "کردن", {"tense": "present_perfect", "polarity": "neg"}),
    ("نەکردبوو", "کردن", {"tense": "past_perfect", "polarity": "neg"}),
    ("نەمکردبوو", "کردن", {"tense": "past_perfect", "polarity": "neg", "agent": "1sg"}),
    ("هاتوومە", "هاتن", {"tense": "present_perfect", "person": "1sg"}),
    ("هاتووم", "هاتن", {"tense": "present_perfect", "variant": "short"}),
    ("هێناویە", "هێنان", {"tense": "present_perfect", "variant": "short"}),
    ("خواردبا", "خواردن", {"tense": "past_subj", "agent": "external"}),
    ("خواردبام", "خواردن", {"tense": "past_subj", "agent": "1sg"}),
    ("خواردبێتم", "خواردن", {"tense": "perfect_subj", "agent": "1sg"}),
    ("خواردبووبا", "خواردن", {"tense": "pluperfect_subj"}),
    ("هاتبایت", "هاتن", {"tense": "past_subj", "person": "2sg"}),
    ("هاتبێتیت", "هاتن", {"tense": "perfect_subj", "person": "2sg"}),
    ("دەکرا", "کردن", {"voice": "passive", "aspect": "progressive"}),
    ("نەدەکرا", "کردن", {"voice": "passive", "aspect": "progressive", "polarity": "neg"}),
    ("نەکرا", "کردن", {"voice": "passive", "polarity": "neg"}),
    ("نەکراوە", "کردن", {"voice": "passive", "tense": "present_perfect", "polarity": "neg"}),
    ("کرابوو", "کردن", {"voice": "passive", "tense": "past_perfect"}),
    ("کراوم", "کردن", {"voice": "passive", "tense": "present_perfect", "person": "1sg"}),
    ("بکرێت", "کردن", {"voice": "passive", "mood": "subjunctive"}),
    ("نەکرێت", "کردن", {"voice": "passive", "mood": "subjunctive", "polarity": "neg"}),
    ("کرابا", "کردن", {"voice": "passive", "tense": "past_subj"}),
])
def test_tenses_printed_in_the_grammars(form, lemma, features):
    readings = [f.features for f in verbs.default_index().lookup(form) if f.lemma == lemma]
    assert any(features.items() <= r.items() for r in readings), readings


@pytest.mark.parametrize("word, segmentation", [
    ("کوردە", "کورد+ە"), ("مامۆستایە", "مامۆستا+یە"), ("سپییە", "سپی+یە"), ("ماڵدایە", "ماڵ+دا+یە"), ("ماڵدام", "ماڵ+دا+م"),
    ("چاکترە", "چاک+تر+ە"), ("سنەیی", "سنە+یی"), ("ڕەشایی", "ڕەش+ایی"), ("بێکار", "بێ+کار"), ("هاوکار", "هاو+کار"),
    ("گوڵەگەنم", "گوڵ+ە+گەنم"), ("دەموچاو", "دەم+و+چاو"), ("شارەوشار", "شار+ەو+شار"), ("کوڕێ", "کوڕ+ێ"), ("کوڕەک", "کوڕ+ەک"),
    ("چرایێک", "چرا+یێک"), ("کەسانێک", "کەس+ان+ێک"), ("کوڕگەل", "کوڕ+گەل"), ("تارانێ", "تاران+ێ"),
    ("کتێبەکانیشم", "کتێب+ەکان+یش+م"), ("ماڵەکە", "ماڵ+ەکە"),
])
def test_nominal_segmentation(word, segmentation):
    lex = SimpleLexicon()
    for w in "کورد مامۆستا سپی ماڵ چاک سنە کار گوڵ گەنم دەم چاو شار کوڕ چرا کەس تاران کتێب".split():
        lex.add(w, "NOUN")
    lex.add("ڕەش", "ADJ")
    assert CkbAnalyzer(lex).best(word).segmentation == segmentation


@pytest.mark.parametrize("word, not_segmentation", [
    ("بووە", "بوو+ە"), ("کۆتایی", "کۆت+ایی"), ("سەرەکی", "سەر+ەک+ی"), ("سەدام", "سە+دا+م"),
])
def test_short_affixes_do_not_overmatch(word, not_segmentation):
    lex = SimpleLexicon()
    for w in "بوو کۆت سەر سەرەک سە دا".split():
        lex.add(w, "NOUN")
    assert CkbAnalyzer(lex).best(word).segmentation != not_segmentation



@pytest.mark.parametrize("word, lemma", [("مەسەلان", "مەسەلە"), ("پەنجەران", "پەنجەرە"), ("شاران", "شار"), ("قوتابخانان", "قوتابخانە")])
def test_plural_of_e_final_noun_drops_e(word, lemma):
    """قوتابخانان is قوتابخانە+ان; when the bare stem is listed too, the commoner word wins."""
    freqs = {"مەسەل": 300, "مەسەلە": 20000, "نام": 460, "نامە": 20584, "پەنجەر": 303, "پەنجەرە": 3464, "شار": 55445, "شارە": 34891, "قوتابخانە": 9000}
    lex = SimpleLexicon(freqs=freqs)
    for w in freqs:
        lex.add(w, "NOUN")
    an = CkbAnalyzer(lex)
    best = an.best(word)
    assert (best.lemma, best.features.get("number")) == (lemma, "pl")
    assert an.best("نامان").pos == "VERB"  # نا+مان "we put" is a verb form, so نامە+ان is not preferred


def test_vocative_endings():
    """کچێ (feminine) and کچینە, کوڕینە (plural) are recognised; ە is one of the readings of final ە."""
    lex = SimpleLexicon()
    for w in ("کچ", "کوڕ", "شیر", "شیرینە"):
        lex.add(w, "NOUN")
    an = CkbAnalyzer(lex)
    assert any(a.lemma == "کچ" and a.features.get("vocative") == "f" for a in an.analyze("کچێ"))
    for word, lemma in (("کچینە", "کچ"), ("کوڕینە", "کوڕ")):
        best = an.best(word)
        assert (best.lemma, best.features.get("vocative"), best.features.get("number")) == (lemma, "pl", "pl")
    assert an.best("شیرینە").lemma == "شیرینە"
    assert not any("vocative" in a.features for a in an.analyze("دەبینە"))  # دەبین+ە is a verb

def test_listed_word_keeps_its_final_e():
    lex = SimpleLexicon()
    lex.add("خان", "NOUN")
    lex.add("خانە", "NOUN")
    assert CkbAnalyzer(lex).best("خانە").segmentation == "خانە"


@pytest.mark.parametrize("word", ["پێ", "لێ", "تێ", "پێم", "لێی", "تێیان", "بۆمان"])
def test_bound_adpositions(word):
    assert CkbAnalyzer().best(word).pos == "ADP"


@pytest.mark.parametrize("form, agent", [
    ("هەڵمگرت", "1sg"), ("هەڵمنەگرت", "1sg"), ("هەڵمدەگرت", "1sg"), ("هەڵمگرتووە", "1sg"), ("هەڵمگرتبوو", "1sg"),
    ("هەڵمگرتبا", "1sg"), ("دامانخست", "1pl"), ("داماننەخست", "1pl"), ("دامانخستووە", "1pl"), ("بەکارمهێنا", "1sg"),
])
def test_clitic_on_the_first_part_in_every_tense(form, agent):
    readings = [f.features for f in verbs.default_index().lookup(form)]
    assert any(r.get("agent") == agent and "variant" not in r for r in readings), readings


@pytest.mark.parametrize("form", ["هەڵنەمگرت", "هەڵدەمگرت", "هەڵگرتوومە", "هەڵگرتم"])
def test_older_clitic_positions_stay_recognised(form):
    readings = verbs.default_index().lookup(form)
    assert readings and all(f.features.get("variant") == "clitic_late" for f in readings if f.features.get("agent"))


@pytest.mark.parametrize("tokens, span, lemma", [
    ("هەڵم گرت", 2, "هەڵگرتن"), ("ڕای گەیاند", 2, "ڕاگەیاندن"), ("هەڵم نەگرت", 2, "هەڵگرتن"), ("هەڵم گرتووە", 2, "هەڵگرتن"),
    ("بەکارم هێنا", 2, "بەکارهێنان"), ("پێک دێم", 2, "پێکهاتن"), ("لێی دا", 2, "لێدان"),
    ("دەست پێ دەکەم", 3, "دەستپێکردن"), ("دەستم پێ کرد", 3, "دەستپێکردن"),
])
def test_lookup_split(tokens, span, lemma):
    n, form = verbs.default_index().lookup_split(tokens.split())
    assert (n, form.lemma) == (span, lemma)


@pytest.mark.parametrize("tokens", ["نان خوارد", "ئەو دەگرم", "کتێب هات", "هەڵمان"])
def test_lookup_split_needs_the_first_part(tokens):
    assert verbs.default_index().lookup_split(tokens.split()) is None


def test_preverb_spacing_classes():
    idx = verbs.default_index().verbs
    assert not idx["هەڵگرتن"].always_split and idx["پێکهاتن"].always_split and idx["بەکارهێنان"].always_split


def test_preverb_der_is_written_apart_and_solid_stays_accepted():
    vi = verbs.default_index()
    v = vi.verbs["دەرچوون"]
    assert v.always_split
    forms = {f.form: verbs.standard_spelling(v, f) for f in verbs.conjugate(v) if not f.features.get("variant")}
    assert forms["دەردەچم"] == "دەر دەچم" and forms["دەرچووم"] == "دەر چووم"
    assert vi.lookup("دەردەچم") and vi.lookup_split(["دەر", "دەچم"])[1].lemma == "دەرچوون"


@pytest.mark.parametrize("word, lemma, features", [
    ("دەتبینم", "بینین", {"person": "1sg", "object": "2sg"}), ("دەیبینم", "بینین", {"person": "1sg", "object": "3sg"}),
    ("دەیبینێت", "بینین", {"person": "3sg", "object": "3sg"}), ("دەمبینیت", "بینین", {"person": "2sg", "object": "1sg"}),
    ("نایناسم", "ناسین", {"person": "1sg", "object": "3sg"}), ("هەڵیدەگرم", "هەڵگرتن", {"person": "1sg", "object": "3sg"}),
    ("بمگرە", "گرتن", {"object": "1sg"}), ("بیگرە", "گرتن", {"object": "3sg"}), ("بینیمیت", "بینین", {"agent": "1sg", "object": "2sg"}),
    ("بینیتم", "بینین", {"agent": "2sg", "object": "1sg"}), ("گرتمی", "گرتن", {"agent": "3sg", "object": "1sg"}),
    ("گرتینی", "گرتن", {"agent": "3sg", "object": "1pl"}), ("بردینیان", "بردن", {"agent": "3pl", "object": "1pl"}),
])
def test_object_clitics(word, lemma, features):
    a = CkbAnalyzer().best(word)
    assert a.lemma == lemma and features.items() <= a.features.items()


@pytest.mark.parametrize("word", ["دەمبینم", "بتگرە", "بیرم", "مەمک"])
def test_no_object_reading(word):
    assert "object" not in CkbAnalyzer().best(word).features


def test_listed_verb_beats_a_clitic_on_a_noun_part():
    known = {v.infinitive: v for v in verbs.load_core_verbs() if not v.preverb and not v.suffix}
    make = lambda inf: verbs.make_verb(inf, True, None, "lexicon", known)
    index = verbs.FormIndex([make("دیاریکردن"), make("دیارکردن")])
    assert CkbAnalyzer(verbs=index).best("دیاریکرد").lemma == "دیاریکردن"
    index = verbs.FormIndex([make("ڕوودان")])
    assert CkbAnalyzer(verbs=index).best("ڕوویدا").lemma == "ڕوودان"


@pytest.mark.parametrize("form, lemma", [
    ("دەکا", "کردن"), ("دەڵێ", "گوتن"), ("دەخوا", "خواردن"), ("دەمەوێ", "ویستن"), ("دەکەی", "کردن"), ("دەبینرێ", "بینین"), ("دەژێت", "ژیان"),
    ("بچۆ", "چوون"), ("بڕۆ", "چوون"), ("مەچۆ", "چوون"), ("نایێم", "هاتن"), ("ویسترا", "ویستن"), ("گرترا", "گرتن"), ("بردرا", "بردن"),
    ("بکەرەوە", "کردنەوە"), ("هاتۆتەوە", "هاتنەوە"), ("ئەچم", "چوون"), ("ئەخوارد", "خواردن"), ("دادەنێم", "دانان"), ("دەخوازم", "خواستن"),
    ("نووسیووە", "نووسین"), ("بینیووە", "بینین"), ("نەبینیووە", "بینین"), ("گەڕاونەوە", "گەڕانەوە"), ("ماونەوە", "مانەوە"), ("کردووتەوە", "کردنەوە"),
])
def test_variants_and_regional_forms(form, lemma):
    assert CkbAnalyzer().best(form).lemma == lemma


@pytest.mark.parametrize("word, pos", [("بێ", "ADP"), ("نا", "PART"), ("نان", "NOUN"), ("برا", "NOUN"), ("با", "NOUN")])
def test_new_verb_forms_do_not_hide_common_words(word, pos):
    assert CkbAnalyzer().best(word).pos == pos


def test_guessing_present_stems():
    known = {v.infinitive: v for v in verbs.load_core_verbs() if not v.preverb and not v.suffix}
    assert verbs.guess_present_stem("دڕا", False) == "دڕێ" and verbs.guess_present_stem("شکا", True) == "شک"
    assert verbs.guess_present_stem("دروو") == "دروو"
    assert verbs.make_verb("پاڵاوتن", None, None, "guess", known).preverb == ""
    for word in ("ترازان", "لەرزان"):
        assert verbs.make_verb(word, None, None, "guess", known).preverb == ""


def test_guessed_verb_in_yan_does_not_take_forms_of_the_real_verb():
    known = {v.infinitive: v for v in verbs.load_core_verbs() if not v.preverb and not v.suffix}
    index = verbs.FormIndex([verbs.make_verb(w, None, None, "lexicon", known) for w in ("دزیان", "دزین")])
    assert [f.lemma for f in index.lookup("دەدزێت")] == ["دزین"]


def test_one_ye_before_ewe_is_a_variant():
    known = {v.infinitive: v for v in verbs.load_core_verbs() if not v.preverb and not v.suffix}
    index = verbs.FormIndex([verbs.make_verb("دۆزینەوە", True, "دۆز", "guess", known)])
    assert all("variant" not in f.features for f in index.lookup("دۆزییەوە"))
    assert all(f.features.get("variant") == "one_ye" for f in index.lookup("دۆزیەوە"))


@pytest.mark.parametrize("word, lemma, segmentation", [
    ("ماسێکە", "ماسی", "ماس+ێکە"), ("پەنجەران", "پەنجەرە", "پەنجەر+ان"), ("بەخێرایی", "خێرا", "بە+خێرا+یی"), ("ئاسنگەر", "ئاسن", "ئاسن+گەر"),
])
def test_recovered_lemmas_and_new_suffixes(word, lemma, segmentation):
    lex = SimpleLexicon()
    for w in ("ماسی", "پەنجەرە", "ئاسن"):
        lex.add(w, "NOUN")
    lex.add("خێرا", "ADJ")
    a = CkbAnalyzer(lex).best(word)
    assert (a.lemma, a.segmentation) == (lemma, segmentation)


def test_both_readings_of_yan_are_returned():
    lex = SimpleLexicon()
    lex.add("مامۆستا", "NOUN")
    glosses = {a.gloss for a in CkbAnalyzer(lex).analyze("مامۆستایان")}
    assert {"STEM+3PL", "STEM+PL"} <= glosses


@pytest.mark.parametrize("word, standard", [("وەکو", "وەکوو"), ("بەرامبەر", "بەرانبەر"), ("نیە", "نییە"), ("ڕۆژئاوا", "ڕۆژاوا")])
def test_validator_names_the_standard_spelling(word, standard):
    assert any(standard in p for p in validate_word(word))


@pytest.mark.parametrize("solid, lemma, written", [
    ("هەڵمگرت", "هەڵگرتن", "هەڵم گرت"), ("هەڵمنەگرت", "هەڵگرتن", "هەڵم نەگرت"), ("هەڵیگرتووە", "هەڵگرتن", "هەڵی گرتووە"),
    ("هەڵدەگرم", "هەڵگرتن", "هەڵدەگرم"), ("هەڵمەگرە", "هەڵگرتن", "هەڵمەگرە"), ("پێکدێم", "پێکهاتن", "پێک دێم"), ("لێمدا", "لێدان", "لێم دا"),
    ("بەکارمهێنا", "بەکارهێنان", "بەکارم هێنا"), ("بەکاردەهێنم", "بەکارهێنان", "بەکار دەهێنم"),
    ("دەستپێدەکەم", "دەستپێکردن", "دەست پێ دەکەم"), ("دەستپێمکرد", "دەستپێکردن", "دەستم پێ کرد"), ("دەکەم", "کردن", "دەکەم"),
])
def test_standard_spelling(solid, lemma, written):
    idx = verbs.default_index()
    forms = [f for f in idx.lookup(solid) if f.lemma == lemma and not f.features.get("variant") and f.features.get("agent") != "external"]
    assert verbs.standard_spelling(idx.verbs[lemma], forms[0]) == written


@pytest.mark.parametrize("written", ["هەڵم گرت", "هەڵم نەگرت", "پێک دێم", "بەکارم هێنا", "دەست پێ دەکەم", "دەستم پێ کرد", "لێم دا"])
def test_the_spelling_we_teach_can_be_read_back(written):
    assert verbs.default_index().lookup_split(written.split()) is not None


@pytest.mark.parametrize("word, latin", [("ماسیی", "masîy"), ("کوردیی", "kurdîy"), ("ماسی", "masî"), ("کۆتایی", "kotayî"), ("سنەیی", "sineyî")])
def test_ezafe_after_a_final_i_is_written_in_latin(word, latin):
    assert to_latin(word) == latin


def test_negative_participle():
    assert any(f.features.get("form") == "past_participle" for f in verbs.default_index().lookup("نەهاتوو"))


def test_brother_is_bira():
    assert to_latin("برا") == "bira" and to_latin("برایەک") == "birayek"


# Verb template slots after Ahmadi (2021), "Hunspell for Sorani Kurdish Spell Checking and Morphological
# Analysis", Table 1, and the rule groups of KLPT's ckb-Arab.aff (Ahmadi 2020); نەشیانبینیبووم is the
# paper's own example of a form its rules do not reach.
@pytest.mark.parametrize("word, lemma, feats", [
    ("دەچمەوە", "چوونەوە", {}),
    ("نەیدەگرتەوە", "گرتن", {"polarity": "neg", "particle": "ewe"}),
    ("ئەهاتە", "هاتن", {"variant": "dialect_ae", "goal": "yes"}),
    ("ڕۆیشتووەتە", "ڕۆیشتن", {"goal": "yes"}),
    ("بمردایە", "مردن", {"mood": "conditional"}),
    ("نەشیانبینیبووم", "بینین", {"additive": "yes", "object": "1sg"}),
    ("هەڵیشیدەگرت", "هەڵگرتن", {"additive": "yes"}),
    ("نەمدەکردن", "کردن", {"object": "2pl|3pl"}),
])
def test_verb_fallback(word, lemma, feats):
    a = CkbAnalyzer().best(word)
    assert (a.lemma, a.pos) == (lemma, "VERB")
    for k, v in feats.items():
        assert a.features.get(k) == v


def test_verb_fallback_leaves_listed_words_alone():
    lex = SimpleLexicon()
    for w, p in (("نەخۆش", "ADJ"), ("گۆشت", "NOUN")):
        lex.add(w, p)
    an = CkbAnalyzer(lex)
    for w in ("نەخۆشن", "گۆشتی"):
        assert an.best(w).pos != "VERB"


@pytest.mark.parametrize("word, lemma", [
    ("شەشەم", "شەشەم"), ("شەشەمین", "شەشەم"), ("سێیەم", "سێیەم"), ("دەیەم", "دەیەم"),
    ("یەکەم", "یەکەم"), ("یەکەمیان", "یەکەم"), ("چوارەمی", "چوارەم"),
])
def test_ordinals(word, lemma):
    a = CkbAnalyzer().best(word)
    assert (a.lemma, a.pos, a.features.get("numtype")) == (lemma, "ADJ", "ord")


def test_ordinal_ending_needs_a_numeral():
    for w in ("زەمین", "شیرین", "دەم", "کەم"):
        assert CkbAnalyzer().best(w).features.get("numtype") is None


@pytest.mark.parametrize("word, lemma, variant", [
    ("هاتمەوانێ", "هاتنەوە", "ewanê"),  # Sulaymaniyah (Ahmadi et al. 2024, Table 4)
    ("گەڕامەو", "گەڕانەوە", "ew"),      # Sanandaj
])
def test_regional_particle(word, lemma, variant):
    a = CkbAnalyzer().best(word)
    assert (a.lemma, a.pos, a.features.get("particle_variant")) == (lemma, "VERB", variant)


def test_declared_preverb_survives_when_base_is_unlisted():
    # ستان is not a verb of its own; the هەڵ row must keep its preverb (not دەهەڵستم)
    idx = verbs.default_index()
    v = idx.verbs["هەڵستان"]
    assert v.preverb == "هەڵ"
    assert not idx.lookup("دەهەڵستم") and not idx.lookup("دەهەڵسم")
    assert verbs.default_index().verbs["پشکووتن"].transitive is False


@pytest.mark.parametrize("word, stem, seg", [
    # Rêzman sample (ckb-rezman-sample), the -کە / -یەکە section: مامۆستایەکە، مەلایەکە، کانییەکە
    ("مامۆستایەکە", "مامۆستا", "مامۆستا+یەکە"),
    ("مەلایەکە", "مەلا", "مەلا+یەکە"),
    ("ماسییەکە", "ماسی", "ماسی+یەکە"),
    # Kim, basic guide PDF p.34 (باوکمە) and Rêzman sample PDF p.8 (کتێبێک): possessive clitic, indefinite
    ("باوکم", "باوک", "باوک+م"),
    ("کتێبێک", "کتێب", "کتێب+ێک"),
])
def test_definite_allomorph_and_short_suffixes(word, stem, seg):
    lex = SimpleLexicon()
    lex.add(stem, "NOUN")
    assert CkbAnalyzer(lex).best(word).segmentation == seg


def test_glide_definite_without_lexicon():
    assert CkbAnalyzer().best("مامۆستایەکە").segmentation == "مامۆستا+یەکە"


def test_glide_definite_beats_listed_ezafe_form():
    # corpora list the ezafe form نامەی (often commoner than نامە); نامەیەکە is still نامە+یەکە
    lex = SimpleLexicon(freqs={"نامە": 2401, "نامەی": 3590})
    lex.add("نامە", "NOUN")
    lex.add("نامەی", "ADJ")
    a = CkbAnalyzer(lex)
    assert a.best("نامەیەکە").segmentation == "نامە+یەکە"
    assert a.best("نامەیەکان").segmentation == "نامە+یەکان"


def test_ewe_verb_keeps_preverb_of_its_base():
    # the lexicon builder derives هەڵسانەوە from the core row هەڵسان (preverb هەڵ, intransitive)
    known = {v.infinitive: v for v in verbs.load_core_verbs()}
    v = verbs.make_verb("هەڵسانەوە", None, None, "lexicon", known)
    assert (v.preverb, v.past, v.present, v.suffix, v.transitive) == ("هەڵ", "سا", "س", "ەوە", False)


def test_listed_indefinite_ranks_under_its_noun():
    # کتێبێک is listed as a headword by the bilingual lists but is کتێب+ێک; کاتێک "when" stays whole
    freqs = {"کتێبێک": 1031, "کتێب": 5883, "کاتێک": 66569, "کات": 30701}
    lex = SimpleLexicon(freqs=freqs)
    for w in freqs:
        lex.add(w, "NOUN")
    a = CkbAnalyzer(lex)
    assert a.best("کتێبێک").segmentation == "کتێب+ێک"
    assert a.best("کاتێک").segmentation == "کاتێک"


# Two person markers on a past verb: a 3rd person agent may come last (گرتمی) or first (گرتیم).
PERSON_ORDER_CASES = [
    # word, agent_last reading, agent_first reading  (agent, object) or None
    ("گرتمی", ("3sg", "1sg"), None),
    ("گرتیم", None, ("3sg", "1sg")),
    ("گرتیانم", None, ("3pl", "1sg")),
    ("بردینیان", ("3pl", "1pl"), None),
    ("بردیانین", None, ("3pl", "1pl")),
    ("گرتمیان", ("3pl", "1sg"), None),  # never "I caught them": that is گرتمن
    ("گرتمن", ("1sg", "2pl|3pl"), ("1sg", "2pl|3pl")),
    ("بینیمیت", ("1sg", "2sg"), ("1sg", "2sg")),
    ("بینیتم", ("2sg", "1sg"), ("2sg", "1sg")),
]


def _roles(an, word):
    a = an.best(word)
    if a is None or "object" not in a.features:
        return None
    return a.features["agent"], a.features["object"]


@pytest.mark.parametrize("word, last, first", PERSON_ORDER_CASES)
def test_person_order_modes(word, last, first):
    assert _roles(CkbAnalyzer(person_order="agent_last"), word) == last
    assert _roles(CkbAnalyzer(person_order="agent_first"), word) == first
    both = [(a.features.get("agent"), a.features.get("object")) for a in CkbAnalyzer().analyze(word)]
    for reading in (last, first):
        if reading:
            assert reading in both
    if last:  # agent last ranks first where a spelling has both readings
        assert _roles(CkbAnalyzer(), word) == last


# Wirya Omer Amin, رێزمانی کار pp. 22-23: agent last only for a 3sg agent, objects are set-2 endings.
@pytest.mark.parametrize("word, reading", [
    ("گرتمی", ("3sg", "1sg")),
    ("گرتیتی", ("3sg", "2sg")),
    ("ناسینی", ("3sg", "1pl")),  # ناسی+ین+ی, one ی written for two
    ("گرتیانم", ("3pl", "1sg")),
    ("بردیانین", ("3pl", "1pl")),
    ("بینیمانیت", ("1pl", "2sg")),
    ("بینیتین", ("2sg", "1pl")),
    ("گرتیم", None),  # 3sg agent first
    ("گرتمیان", None),  # neither they -> me nor I -> them in this system
    ("گرتتی", None),  # clitic object
])
def test_person_order_agent_last_3sg(word, reading):
    assert _roles(CkbAnalyzer(person_order="agent_last_3sg"), word) == reading


@pytest.mark.parametrize("word", ["گرتتانی", "گرتمانی", "گرتتانیان"])
def test_plural_clitics_are_not_past_objects(word):
    # مان, تان, یان cannot be the object of a past verb: only the ending ن (گرتنی)
    assert not [a for a in CkbAnalyzer().analyze(word) if "object" in a.features]


def test_clitic_t_object_is_informal():
    a = CkbAnalyzer().best("گرتتی")
    assert (a.features["agent"], a.features["object"], a.features.get("spelling")) == ("3sg", "2sg", "informal")
    assert "spelling" not in CkbAnalyzer().best("گرتیتی").features


def test_object_ending_n_is_only_an_alternative():
    an = CkbAnalyzer()
    assert an.best("ناردنی").pos != "VERB"  # ناردنی پەیام: the verbal noun with the ezafe
    readings = [(a.features.get("agent"), a.features.get("object")) for a in an.analyze("ناردنی") if a.pos == "VERB"]
    assert ("3sg", "2pl|3pl") in readings
    assert ("3sg", "2pl|3pl") in [(a.features.get("agent"), a.features.get("object")) for a in an.analyze("ناسینی")]


def test_person_order_glosses_and_feature():
    a = CkbAnalyzer().best("گرتمی")
    assert (a.segmentation, a.gloss, a.features["order"]) == ("گرت+م+ی", "VERB+P.1SG+A.3SG", "agent_last")
    a = CkbAnalyzer().best("گرتیانم")
    assert (a.segmentation, a.gloss, a.features["order"]) == ("گرت+یان+م", "VERB+A.3PL+P.1SG", "agent_first")


def test_person_order_rejects_unknown_value():
    with pytest.raises(ValueError):
        CkbAnalyzer(person_order="object_first")


@pytest.mark.parametrize("word, seg", [("باشن", "باش+ن"), ("باشین", "باش+ین"), ("گەورەیت", "گەورە+یت")])
def test_adjective_copula(word, seg):
    assert CkbAnalyzer().best(word).segmentation == seg


@pytest.mark.parametrize("word, seg, gloss", [
    ("بینییانین", "بینی+یان+ین", "VERB+A.3PL+P.1PL"),
    ("بینیانین", "بینی+ان+ین", "VERB+A.3PL+P.1PL"),  # one ی written for two
    ("بینیانم", "بینی+ان+م", "VERB+A.3PL+P.1SG"),
])
def test_agent_first_on_stems_in_i(word, seg, gloss):
    a = CkbAnalyzer().best(word)
    assert (a.segmentation, a.gloss) == (seg, gloss)


def test_informal_copula_without_glide():
    an = CkbAnalyzer()
    a = an.best("کوردیە")
    assert (a.segmentation, a.features.get("spelling")) == ("کوردی+ە", "informal")
    assert an.best("کوردییە").segmentation == "کوردی+یە"  # the standard spelling ranks first


def test_informal_copula_only_on_known_i_word():
    lex = SimpleLexicon()
    for w, p in (("بار", "NOUN"), ("ئاسایی", "ADJ"), ("بەتاڵ", "ADJ")):
        lex.add(w, p)
    an = CkbAnalyzer(lex)
    assert an.best("ئاساییە").segmentation == "ئاسایی+ە"
    assert all(a.lemma != "بار" for a in an.analyze("بارزانیە"))  # not بار+زانی+ە: بارزانی is not listed
    assert all(a.lemma != "تاڵ" for a in an.analyze("بەتاڵن"))  # not بە+تاڵ+ن


@pytest.mark.parametrize("word, seg", [("دۆستانتان", "دۆست+ان+تان"), ("ژنانمان", "ژن+ان+مان"), ("کوردستان", "کورد+ستان")])
def test_plural_and_possessor_stack(word, seg):
    assert CkbAnalyzer().best(word).segmentation == seg


def test_plural_stack_not_on_an_stems():
    lex = SimpleLexicon()
    for w, p in (("ژن", "NOUN"), ("ژنان", "NOUN"), ("تاڵ", "ADJ"), ("تاڵان", "NOUN"), ("سۆز", "NOUN"), ("سۆزانی", "ADJ")):
        lex.add(w, p)
    an = CkbAnalyzer(lex)
    assert an.best("ژنانمان").segmentation == "ژن+ان+مان"
    assert an.best("تاڵانیان").segmentation == "تاڵان+یان"  # loot, not the plural of تاڵ
    assert an.best("سۆزانیە").segmentation == "سۆزانی+ە"  # the known ی-word, not سۆز+ان+ی+ە


@pytest.mark.parametrize("word, feats", [
    ("نیم", {"polarity": "neg", "person": "1sg"}),
    ("نیت", {"polarity": "neg", "person": "2sg"}),
    ("نین", {"polarity": "neg", "number": "pl"}),
    ("نیە", {"polarity": "neg"}),
    ("هەین", {"polarity": "pos", "person": "1pl"}),
    ("هەن", {"polarity": "pos", "number": "pl"}),
])
def test_existential_person_forms(word, feats):
    # Oxford Handbook of Kurdish Linguistics ch03 §3.4.4.1, p. 70: he-/nî- take the copular endings
    best = CkbAnalyzer(SimpleLexicon()).best(word)
    assert best.pos == "VERB" and best.features.get("existential") == "yes"
    assert all(best.features.get(k) == v for k, v in feats.items())


@pytest.mark.parametrize("word", ["هەنێک", "هەنێکیان", "نیەکان", "هەیتێکی", "بەهەن", "هەینیان"])
def test_existential_person_forms_stand_alone(word):
    # a suffix or a preposition on هەن, نیە … is not the existential: هەنێک is "some", not هەن+ێک
    lex = SimpleLexicon(freqs={"هەن": 50, "نیە": 50})
    lex.add("هەن", "ADV")
    lex.add("نیە", "ADJ")
    assert all(a.pos != "VERB" for a in CkbAnalyzer(lex).analyze(word))


@pytest.mark.parametrize("word, lemma, tense", [
    ("سەرکەوتم", "سەرکەوتن", "past"),  # Oxford Handbook ch11 Rule 4, p. 318
    ("سەردەکەوین", "سەرکەوتن", "present"),
    ("هەڵکەوت", "هەڵکەوتن", "past"),  # Oxford Handbook ch11 Table 11.11, p. 322
])
def test_preverb_kewtin_verbs(word, lemma, tense):
    best = CkbAnalyzer(SimpleLexicon()).best(word)
    assert (best.pos, best.lemma, best.features.get("tense")) == ("VERB", lemma, tense)


def test_function_word_verbs_get_no_paradigm():
    # هەین, هەن, نین end in ن like an infinitive; a paradigm for them read دەهاتە and ناهات as هەین
    from zimankit.lexicon.builder import Dialect, Lemma, lexicon_verbs
    d = Dialect("ckb")
    lemmas = {w: Lemma(w, {"VERB"}) for w in ("هەین", "هەن", "نین", "گەیاندن")}
    verbs = lexicon_verbs(lemmas, [], d)
    assert [v.infinitive for v in verbs] == ["گەیاندن"]
