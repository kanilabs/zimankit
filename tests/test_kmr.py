import pytest

from zimankit.skills_kmr import verbs
from zimankit.skills_kmr.morphology import KmrAnalyzer
from zimankit.shared_utils.schema import SimpleLexicon
from zimankit.skills_kmr.orthography import lower, normalize, validate_word
from zimankit.skills_kmr.phonology_ipa import KmrG2POptions, to_ipa
from zimankit.skills_kmr.syntax import detect_alignment
from zimankit.skills_kmr.translit import to_arabic


def test_normalize():
    assert normalize("Kürdistan") == "Kûrdistan"
    assert normalize("şéwe") == "şêwe"
    assert lower("ÎRO") == "îro" and lower("İro") == "iro"


def test_validate():
    assert validate_word("jinekê") == []
    assert validate_word("Erdoğan")


@pytest.mark.parametrize("w, ipa", [("xwarin", "xʷaːɾɯn"), ("rojname", "roːʒnaːmɛ"), ("'erd", "ʕɛɾd")])
def test_ipa(w, ipa):
    assert to_ipa(w) == ipa


def test_narrow():
    assert to_ipa("p'ir", KmrG2POptions(narrow=True)) == "pɪɾ"
    assert to_ipa("HDP'ê") == "hdpeː"
    assert to_ipa("bang", KmrG2POptions(narrow=True)) == "baːŋɡ"


def test_paradigm():
    idx = verbs.default_index()
    assert {f.lemma for f in idx.lookup("dibînim")} == {"dîtin"}
    assert idx.lookup("tê")[0].lemma == "hatin"
    assert idx.lookup("nizanim")[0].features["polarity"] == "neg"
    assert idx.lookup("radibim")[0].lemma == "rabûn"


def test_gender_from_lexicon():
    lex = SimpleLexicon()
    lex.add("mal", "NOUN", "f")
    lex.add("bav", "NOUN", "m")
    an = KmrAnalyzer(lex)
    assert an.best("malê").features["case"] == "obl"
    assert an.best("bavê").features["ezafe"] == "yes"


@pytest.mark.parametrize("sentence, alignment, ok", [
    ("Ez te dibînim.", "accusative", True),
    ("Min tu dîtî.", "ergative", True),
    ("Min ew dîtin.", "ergative", True),
    ("Min tu dîtim.", "ergative", False),
    ("Ez hatim.", "accusative", True),
])
def test_ergativity(sentence, alignment, ok):
    r = detect_alignment(sentence)
    assert r.alignment == alignment and r.agreement_ok is ok


def test_translit():
    assert to_arabic("roj") == "ڕۆژ"
    assert to_arabic("mirov") == "مرۆڤ"
    assert to_arabic("inca") == "ئنجا"


@pytest.mark.parametrize("stem, gender", [("jin", "f"), ("mal", "f"), ("bav", "m"), ("mirov", "m"), ("xanî", "m"), ("çiya", "m")])
def test_decline_round_trip(stem, gender):
    """Every generated case form is analysed back to its stem with the cell's features."""
    from zimankit.skills_kmr.morphology import decline

    lex = SimpleLexicon()
    lex.add(stem, "NOUN", gender)
    an = KmrAnalyzer(lex)
    expect = {"obl": ("case", "obl"), "ez": ("ezafe", "yes")}
    for cell, form in decline(stem, gender):
        if form is None or form == stem or cell.startswith("voc"):
            continue
        readings = [a for a in an.analyze(form) if a.lemma == stem]
        assert readings, (cell, form)
        kind = cell.split(".")[1]
        if kind in expect:
            k, v = expect[kind]
            assert any(a.features.get(k) == v for a in readings), (cell, form)


def test_decline_forms():
    from zimankit.skills_kmr.morphology import decline

    assert dict(decline("xanî", "m"))["def.ez.sg"] == "xaniyê"
    assert dict(decline("jin", "f"))["ind.ez.sg"] == "jineke"
    assert dict(decline("mirov", "m"))["ind.ez.sg"] == "mirovekî"


@pytest.mark.parametrize("inf, cell, form", [
    ("hatin", ("imperative", "neg", "2sg"), "neyê"),
    ("axaftin", ("present", None, "1sg"), "diaxivim"),
    ("axaftin", ("present", "neg", "1sg"), "naxivim"),
    ("anîn", ("past", None, "2sg"), "aniyî"),
    ("şûştin", ("imperative", "neg", "pl"), "neşon"),
    # Thackston, Kurmanji Kurdish: A Reference Grammar §20; Hînker 2 p. 54
    ("hatin", ("present_perfect", None, "2sg"), "hatiye"),
    ("çûn", ("present_perfect", None, "2sg"), "çûye"),
    ("çûn", ("present_perfect", None, "2sg"), "çûyiye"),
    ("hatin", ("present_perfect", "neg", "2sg"), "nehatiye"),
    ("dîtin", ("present_perfect", "neg", "3sg"), "nedîtiye"),
    # Hînker 2 p. 68 (nehatibûm ...), Thackston §21
    ("hatin", ("past_perfect", "neg", "1sg"), "nehatibûm"),
    # Thackston §22: past subjunctive, bi- optional
    ("hatin", ("perfect_subj", None, "1sg"), "bihatibim"),
    ("hatin", ("perfect_subj", None, "1sg"), "hatibim"),
    ("dîtin", ("perfect_subj", None, "3sg"), "bidîtibe"),
    ("hatin", ("perfect_subj", "neg", "2sg"), "nehatibî"),
])
def test_verb_regressions(inf, cell, form):
    v = next(v for v in verbs.load_core_verbs() if v.infinitive == inf)
    kind, pol, person = cell
    forms = [f.form for f in verbs.conjugate(v)
             if (f.features.get("tense") == kind or f.features.get("mood") == kind)
             and f.features.get("polarity") == pol and f.features.get("person", "").replace("2pl", "pl") == person
             and f.features.get("aspect") in (None, "perfective")]
    assert form in forms


def test_istan_derivation():
    lex = SimpleLexicon()
    lex.add("kurd", "NOUN", "m")
    assert KmrAnalyzer(lex).best("Kurdistan").segmentation == "kurd+istan"


@pytest.mark.parametrize("word,seg,pos", [
    ("xwendingeh", "xwendin+geh", "NOUN"),  # place suffix -geh
    ("çayxane", "çay+xane", "NOUN"),        # place suffix -xane
    ("mêrane", "mêr+ane", "ADV"),           # adverbialiser -ane
])
def test_geh_xane_ane_derivations(word, seg, pos):
    # Regression: these DERIVATIONS entries were trapped inside a trailing comment.
    lex = SimpleLexicon()
    for stem in ("xwendin", "çay", "mêr"):
        lex.add(stem, "NOUN", "m")
    best = KmrAnalyzer(lex).best(word)
    assert (best.segmentation, best.pos) == (seg, pos)


def test_brother_is_bira():
    assert validate_word("bira") == [] and validate_word("birayê") == []
    assert validate_word("bra") == ["the standard spelling is bira"]


@pytest.mark.parametrize("word, lemma", [
    ("bêje", "gotin"), ("bêjin", "gotin"),            # bi- dropped before the stem's b
    ("najimêrim", "jimartin"), ("jimartiye", "jimartin"), ("hejmartiye", "hejmartin"),
    ("vedişêre", "veşartin"), ("dispêrim", "spartin"),  # -art- / -êr-
])
def test_art_stems_and_bare_imperative(word, lemma):
    a = KmrAnalyzer().best(word)
    assert (a.lemma, a.pos) == (lemma, "VERB")


def test_bare_imperative_only_drops_bi():
    v = verbs.make_verb("vegotin", known={c.infinitive: c for c in verbs.load_core_verbs()})
    forms = {f.form for f in verbs.conjugate(v)}
    assert "vebêje" in forms and "vejin" not in forms and "veje" not in forms


def test_guess_art_present_stem():
    assert verbs.guess_present_stem("hinart") == "hinêr"


def test_comparative_after_t():
    lex = SimpleLexicon()
    lex.add("pêwist", "ADJ")
    assert KmrAnalyzer(lex).best("pêwistir").lemma == "pêwist"


def test_present_perfect_2sg_is_not_iyi():
    # Thackston §20: tu hatiye (= 3sg); hatiyî is not a perfect form
    v = next(v for v in verbs.load_core_verbs() if v.infinitive == "hatin")
    perf = {f.form for f in verbs.conjugate(v) if f.features.get("tense") == "present_perfect"}
    assert "hatiyî" not in perf


@pytest.mark.parametrize("sentence, agent, ok", [
    ("Min ew nedîtiye.", "Min", True),                 # Thackston §20.1, negative perfect
    ("Tu hatiye.", "Tu", True),                         # 2sg = 3sg perfect
    ("Ez hatiye.", "Ez", False),
    ("Gelo ew jî wek min winda bûye.", "ew", True),    # gelo is a particle, not an argument
    ("Min ew bidîtibe.", "Min", True),                  # Thackston §22, ergative past subjunctive
])
def test_alignment_perfects_and_particles(sentence, agent, ok):
    r = detect_alignment(sentence)
    assert r.agent is not None and r.agent.token == agent
    assert r.agreement_ok is ok


@pytest.mark.parametrize("sentence, verb", [
    ("Min gotim ku ez dê werim.", "gotim"),   # Thackston §18.5: "Min gotim ku…" (not min got)
    ("Min dîtim ku ew hat.", "dîtim"),         # Thackston §18.5: "Min dîtim ku…"; main clause, not hat
])
def test_loss_of_ergativity_before_ku(sentence, verb):
    r = detect_alignment(sentence)
    assert r.verb == verb and r.agreement_ok is True
    assert any("18.5" in n for n in r.notes)


def test_oblique_patient_is_flagged():
    r = detect_alignment("Min te dît.")
    assert any("'te' is oblique" in n and "'tu'" in n for n in r.notes)
    assert detect_alignment("Min gotim.").agreement_ok is None  # no ku-clause: no §18.5 licence


def test_listed_derived_word_stays_whole():
    # pirtûkxane is a listed word: pirtûkxane+ya, not pirtûk+xane+ya; an unlisted one still splits
    lex = SimpleLexicon(freqs={"pirtûk": 900, "pirtûkxane": 400, "derman": 500})
    lex.add("pirtûk", "NOUN")
    lex.add("pirtûkxane", "NOUN", "f")
    lex.add("derman", "NOUN")
    a = KmrAnalyzer(lex)
    assert a.best("pirtûkxaneya").segmentation == "pirtûkxane+ya"
    assert a.best("dermanxaneyê").segmentation == "derman+xane+yê"
    assert a.best("rihetir").pos == "ADJ"


def test_second_person_copula_is_written_apart():
    # Hînker 1 pp. 6, 14: "Tu ji ku derê yî?", "Tu Zozan î"
    a = KmrAnalyzer(SimpleLexicon())
    for w in ("î", "yî"):
        best = a.best(w)
        assert (best.pos, best.features.get("copula"), best.features.get("person")) == ("AUX", "yes", "2sg")


def test_standin_is_a_core_verb():
    # bistînim is bi- + stîn + -im of standin, not b- + istîn of the variant istandin
    a = KmrAnalyzer(SimpleLexicon())
    for w, mood in (("distînim", "indicative"), ("bistînim", "subjunctive"), ("nastîne", "indicative")):
        best = a.best(w)
        assert (best.lemma, best.pos, best.features.get("mood")) == ("standin", "VERB", mood)


@pytest.mark.parametrize("sentence, agent, obj", [
    ("Nermînê pirtûk xwend.", "Nermînê", "pirtûk"),   # a name the lexicon does not know, oblique -ê
    ("Mirovî nan xwar.", "Mirovî", "nan"),             # oblique -î
    ("Jinê ez dîtim.", "Jinê", "ez"),
])
def test_unknown_oblique_noun_is_the_agent(sentence, agent, obj):
    r = detect_alignment(sentence)
    assert r.alignment == "ergative"
    assert (r.agent.token, r.object.token) == (agent, obj)


@pytest.mark.parametrize("word, person", [("ezê", "1sg"), ("tuyê", "2sg"), ("emê", "1pl"), ("hûnê", "2pl")])
def test_pronoun_with_future_e(word, person):
    # Ibrahim Osman, Rêzimana Kurdî p. 102: "Ezê biçim deştê"; ê is the future, not the oblique ending
    best = KmrAnalyzer(SimpleLexicon()).best(word)
    assert (best.pos, best.features.get("person"), best.features.get("case"), best.features.get("tense")) == ("PRON", person, "dir", "fut")


@pytest.mark.parametrize("word, broad, narrow", [
    ("kiṛî", "kɪriː", "kʰɪriː"),  # dark ṛ is the trill, like rr (Oxford Handbook ch08, p. 229-234)
    ("keṛ", "kɛr", "kʰɛr"),
    ("zeḷam", "zɛɫaːm", "zɛɫaːm"),  # dark ḷ
    ("ṭarî", "taːɾiː", "tˤaːɾiː"),  # emphatic, pharyngealised only in narrow mode
])
def test_dotted_transcription_letters(word, broad, narrow):
    assert to_ipa(word) == broad
    assert to_ipa(word, KmrG2POptions(narrow=True)) == narrow
