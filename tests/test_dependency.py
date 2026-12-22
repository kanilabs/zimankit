"""Sentence structure: heads and relations for the patterns the rules are meant to cover."""

import pytest

from zimankit.dependency import parse


def rels(sentence: str) -> list[tuple[str, str, int]]:
    return [(w.text, w.deprel, w.head) for w in parse(sentence).tokens]


@pytest.mark.parametrize("sentence, expected", [
    # Sorani: adpositions without a noun, copula after -دا and with a person ending, definite ezafe
    ("پێی وت.", [("پێی", "obl", 2), ("وت", "root", 0), (".", "punct", 2)]),
    ("پارەم پێ نەما.", [("پارەم", "nsubj", 3), ("پێ", "obl", 3), ("نەما", "root", 0), (".", "punct", 3)]),
    ("بۆمی نووسی.", [("بۆمی", "obl", 2), ("نووسی", "root", 0), (".", "punct", 2)]),
    # verbs written over several tokens
    ("هەڵم گرت.", [("هەڵم", "compound:prt", 2), ("گرت", "root", 0), (".", "punct", 2)]),
    ("ڕای گەیاند.", [("ڕای", "compound:prt", 2), ("گەیاند", "root", 0), (".", "punct", 2)]),
    ("دەستم پێ کرد.", [("دەستم", "compound:lvc", 3), ("پێ", "compound:prt", 3), ("کرد", "root", 0), (".", "punct", 3)]),
    ("دەستم لێ دا.", [("دەستم", "obj", 3), ("لێ", "compound:prt", 3), ("دا", "root", 0), (".", "punct", 3)]),
    ("من کتێبەکەم هەڵ گرت.", [("من", "nsubj", 4), ("کتێبەکەم", "obj", 4), ("هەڵ", "compound:prt", 4), ("گرت", "root", 0), (".", "punct", 4)]),
    # subordinate clauses: the main verb stays the root
    ("دەچم بۆ سەیران، کە بەهار هات.", [("دەچم", "root", 0), ("بۆ", "case", 3), ("سەیران", "obl", 1), ("،", "punct", 1), ("کە", "mark", 7), ("بەهار", "nsubj", 7), ("هات", "advcl", 1), (".", "punct", 1)]),
    ("پیاوەکەی کە نانی خوارد مێوان بوو.", [("پیاوەکەی", "nsubj", 6), ("کە", "mark", 4), ("نانی", "obj", 4), ("خوارد", "acl:relcl", 1), ("مێوان", "obl", 6), ("بوو", "root", 0), (".", "punct", 6)]),
    # free order, and a passive subject
    ("نان من دەخۆم.", [("نان", "obj", 3), ("من", "nsubj", 3), ("دەخۆم", "root", 0), (".", "punct", 3)]),
    ("نامەکە نێردرا.", [("نامەکە", "nsubj:pass", 2), ("نێردرا", "root", 0), (".", "punct", 2)]),
    # a frame with a demonstrative
    ("لەو شارەدا تۆم بینی.", [("لەو", "case", 2), ("شارەدا", "obl", 4), ("تۆم", "obj", 4), ("بینی", "root", 0), (".", "punct", 4)]),
    # an object clitic on the verb
    ("ئەو دەیبینێت.", [("ئەو", "nsubj", 2), ("دەیبینێت", "root", 0), (".", "punct", 2)]),
    ("پێی لێ هەڵگرت.", [("پێی", "obj", 3), ("لێ", "obl", 3), ("هەڵگرت", "root", 0), (".", "punct", 3)]),
    ("من لە ماڵدام.", [("من", "nsubj", 3), ("لە", "case", 3), ("ماڵدام", "root", 0), (".", "punct", 3)]),
    ("تۆ زیرەکیت.", [("تۆ", "nsubj", 2), ("زیرەکیت", "root", 0), (".", "punct", 2)]),
    ("پیاوە باشەکە هات.", [("پیاوە", "nsubj", 3), ("باشەکە", "amod", 1), ("هات", "root", 0), (".", "punct", 3)]),
    ("دەرگا گەورەکە داخرا.", [("دەرگا", "nsubj:pass", 3), ("گەورەکە", "amod", 1), ("داخرا", "root", 0), (".", "punct", 3)]),
    # … but not a subject before a definite object
    ("مامۆستا کتێبەکە دەخوێنێت.", [("مامۆستا", "nsubj", 3), ("کتێبەکە", "obj", 3), ("دەخوێنێت", "root", 0), (".", "punct", 3)]),
    # Sorani past transitive: the agent clitic sits on the object
    ("نانم خوارد.", [("نانم", "obj", 2), ("خوارد", "root", 0), (".", "punct", 2)]),
    # ergative: oblique agent, direct object
    ("Min pirtûk xwend.", [("Min", "nsubj", 3), ("pirtûk", "obj", 3), ("xwend", "root", 0), (".", "punct", 3)]),
    # ezafe, preposition
    ("Min pirtûka nû li dibistanê xwend.", [("Min", "nsubj", 6), ("pirtûka", "obj", 6), ("nû", "amod", 2), ("li", "case", 5),
                                            ("dibistanê", "obl", 6), ("xwend", "root", 0), (".", "punct", 6)]),
    # present tense, possessor, object without case marking
    ("Jina min nan dixwe.", [("Jina", "nsubj", 4), ("min", "nmod:poss", 1), ("nan", "obj", 4), ("dixwe", "root", 0), (".", "punct", 4)]),
    # goal after the verb
    ("Ez diçim malê.", [("Ez", "nsubj", 2), ("diçim", "root", 0), ("malê", "obl", 2), (".", "punct", 2)]),
    # copula
    ("Ew baş e.", [("Ew", "nsubj", 2), ("baş", "root", 0), ("e", "cop", 2), (".", "punct", 2)]),
    # coordination of nouns and of verbs, two-word preposition
    ("Ez û tu diçin bajêr.", [("Ez", "nsubj", 4), ("û", "cc", 3), ("tu", "conj", 1), ("diçin", "root", 0), ("bajêr", "obl", 4), (".", "punct", 4)]),
    ("Wî nan xwar û çû.", [("Wî", "nsubj", 3), ("nan", "obj", 3), ("xwar", "root", 0), ("û", "cc", 5), ("çû", "conj", 3), (".", "punct", 3)]),
    ("Ez ji bo te nameyek dinivîsim.", [("Ez", "nsubj", 6), ("ji", "case", 4), ("bo", "case", 4), ("te", "obl", 6), ("nameyek", "obj", 6),
                                        ("dinivîsim", "root", 0), (".", "punct", 6)]),
    # Sorani: subject, object, ezafe, preposition
    ("کوڕەکە کتێبێکی نوێی لە قوتابخانە خوێندەوە.", [("کوڕەکە", "nsubj", 6), ("کتێبێکی", "obj", 6), ("نوێی", "amod", 2), ("لە", "case", 5),
                                                   ("قوتابخانە", "obl", 6), ("خوێندەوە", "root", 0), (".", "punct", 6)]),
    # Sorani: goal -ە on the verb, demonstrative ئەو … -ە, copula -ە
    ("من دەچمە ماڵەوە.", [("من", "nsubj", 2), ("دەچمە", "root", 0), ("ماڵەوە", "obl", 2), (".", "punct", 2)]),
    ("ئەو پیاوە باشە.", [("ئەو", "det", 2), ("پیاوە", "nsubj", 3), ("باشە", "root", 0), (".", "punct", 3)]),
    ("من و تۆ دەچینە بازاڕ.", [("من", "nsubj", 4), ("و", "cc", 3), ("تۆ", "conj", 1), ("دەچینە", "root", 0), ("بازاڕ", "obl", 4), (".", "punct", 4)]),
])
def test_structure(sentence, expected):
    assert rels(sentence) == expected


def test_split_verb_reading_reaches_the_last_word():
    verb = parse("هەڵم نەگرت.").tokens[1]
    assert (verb.lemma, verb.upos, verb.features["agent"], verb.features["polarity"]) == ("هەڵگرتن", "VERB", "1sg", "neg")


def test_split_verb_does_not_join_across_punctuation():
    assert parse("هەڵم، گرت.").tokens[0].upos != "PART"


@pytest.mark.parametrize("sentence, lemma, number", [("ئەو دەرگایە باشە.", "دەرگا", "sg"), ("ئەم پیاوانە هاتن.", "پیاو", "pl"), ("ئەو پیاوەی کە هات.", "پیاو", "sg")])
def test_demonstrative_frame(sentence, lemma, number):
    noun = parse(sentence).tokens[1]
    assert parse(sentence).tokens[0].upos == "DET" and noun.lemma == lemma and noun.features["number"] == number


def test_sorani_grammar_terms():
    assert parse("نامەکە نێردرا.").tokens[0].kurdish == "جێگری بکەر"
    predicate = parse("ئەو پیاوە باشە.").tokens
    assert predicate[1].kurdish == "نیهاد" and predicate[2].kurdish == "تەواوکەری کاری ناتەواو"


@pytest.mark.parametrize("sentence, part", [
    ("من نان خوارد.", "agent clitic"), ("هاتمان.", "هاتین"), ("نان خواردم.", "نانم"), ("نان خواردوومە.", "نانم"),
    ("کار کردم.", "کارم"), ("من دەچیت.", "1sg"), ("پیاوەکە دەچن.", "Usage"),
])
def test_sorani_agreement_warnings(sentence, part):
    assert any(part in n for n in parse(sentence).notes), parse(sentence).notes


@pytest.mark.parametrize("sentence", ["من نانم خوارد.", "ئازاد نانی خوارد.", "هاتین.", "من دەچم.", "پیاوەکە هات.", "نانم خوارد.", "نانم خواردووە.", "خواردم.", "کارم کرد."])
def test_no_agreement_warning(sentence):
    assert not [n for n in parse(sentence).notes if "agreement" in n or "Usage" in n]


@pytest.mark.parametrize("sentence, correction", [
    ("navê min rojdae.", "navê min rojda ye."), ("Navê min Rojdae.", "Navê min Rojda ye."),
    ("navê min rojdaye.", "navê min rojda ye."), ("navê min dilêre.", "navê min dilêr e."),
    ("navê min rojda e.", "navê min rojda ye."), ("navê min dilêr ye.", "navê min dilêr e."),
    ("Navê min Rojda.", "Navê min Rojda ye."), ("Ew başe.", "Ew baş e."), ("Ez baş e.", "Ez baş im."),
    ("Ez xwendekarim.", "Ez xwendekar im."), ("Min tu dîtim.", "Min tu dîtî."), ("Ez hatin.", "Ez hatim."),
    ("Ez te dibîne.", "Ez te dibînim."), ("Tu diçim.", "Tu diçî."),
])
def test_kurmanji_issues_suggest_a_correction(sentence, correction):
    p = parse(sentence)
    assert p.issues and p.correction == correction, (p.issues, p.correction)


def test_kurmanji_issue_offers_both_readings():
    issue = parse("navê min dilêre.").issues[0]
    assert (issue["replacement"], issue["alternative"]) == ("dilêr e", "dilêre ye")
    assert issue["alternative_sentence"] == "navê min dilêre ye."


@pytest.mark.parametrize("sentence", [
    "navê min rojda ye.", "navê min dilêr e.", "Ez mamoste me.", "Em mamoste ne.", "Tu baş î.", "Ew baş e.",
    "Ev xaniyê min e.", "Hewa sar e.", "Tu çawa yî?", "Navê te çi ye?", "Ev pirtûka me.", "Pirtûka nû.",
    "Min pirtûka nû li dibistanê xwend.", "Min ew dît.", "Ez û tu diçin bajêr.", "Em hatin.",
    "Zarok li baxçe dilîzin.", "Zarok li baxçe dilîze.", "Min sêv xwarin.", "Min sêv xwar.",
])
def test_kurmanji_no_issue(sentence):
    p = parse(sentence)
    assert not p.issues and not p.correction, p.issues


def test_sorani_coordinated_subject_is_plural():
    assert not [n for n in parse("من و تۆ دەچینە بازاڕ.").notes if "agreement" in n]
    assert [n for n in parse("من دەچێت.").notes if "agreement" in n]


def test_terms_in_three_languages():
    subject, possessor, predicate = parse("Navê min Rojda ye.").tokens[:3]
    assert subject.relation_terms == {"en": "subject", "kmr": "kirde", "ckb": "نیهاد"}
    assert subject.pos_terms == {"en": "noun", "kmr": "navdêr", "ckb": "ناو"}
    assert possessor.relation_terms["ckb"] == "دیارخەر" and possessor.pos_terms["kmr"] == "cînav"
    assert predicate.relation_terms == {"en": "predicate", "kmr": "", "ckb": "تەواوکەری کاری ناتەواو"}
    assert subject.kurdish == "kirde" and predicate.kurdish == "navdêr"
    verb = parse("کوڕەکە کتێبێکی خوێندەوە.").tokens[2]
    assert verb.pos_terms == {"en": "verb", "kmr": "lêker", "ckb": "کردار"} and verb.kurdish == "کردار"


def test_kurmanji_vowel_copula_and_inflected_preposition():
    words = parse("Ez mamoste me.").tokens
    assert (words[2].upos, words[2].deprel) == ("AUX", "cop")
    assert parse("navê min rojda ye.").tokens[0].upos == "NOUN"


def test_every_word_reaches_the_root():
    for s in ("Min pirtûka nû li dibistanê xwend.", "Ez ji bo te nameyek dinivîsim, lê tu nahêyî.", "کوڕەکە کە هات، من چووم."):
        toks = parse(s).tokens
        assert sum(w.head == 0 for w in toks) == 1
        for w in toks:
            seen, h = set(), w
            while h.head:
                assert h.id not in seen
                seen.add(h.id)
                h = toks[h.head - 1]


def test_ergative_explanation_and_agreement():
    p = parse("Min tu dîtim.")
    verb = p.tokens[2]
    assert p.order == "subject object verb" and p.alignment["agreement_ok"] is False
    assert "ergative" in verb.detail and "Agreement problem" in verb.detail
    assert "oblique case" in p.tokens[0].detail
    assert "Agreement problem" not in parse("Min tu dîtî.").tokens[2].detail


def test_coordinated_subject_is_not_an_agreement_error():
    assert "Agreement problem" not in parse("Ez û tu diçin bajêr.").tokens[3].detail


def test_labels_and_kurdish_terms():
    kmr = parse("Min pirtûk xwend.").tokens
    assert (kmr[0].relation, kmr[0].kurdish, kmr[1].kurdish) == ("subject", "kirde", "bireser")
    ckb = parse("ئەو پیاوە باشە.").tokens
    assert ckb[2].relation == "predicate" and ckb[2].kurdish == "تەواوکەری کاری ناتەواو" and ckb[1].kurdish == "نیهاد"
    assert parse("").tokens == []


def test_prefers_the_simplest_fitting_reading():
    assert parse("Min li dibistanê xwend.").tokens[2].segmentation == "dibistan+ê"
    assert parse("کتێبێکی نوێ").tokens[0].segmentation == "کتێب+ێک+ی"


def test_function_and_module_do_not_collide():
    import zimankit

    assert zimankit.parse("Ew baş e.").lang == "kmr"
    assert zimankit.parse("Ew baş e.").tokens[1].deprel == "root"


@pytest.mark.parametrize("sentence, roles", [
    ("Nermînê pirtûk xwend.", {"Nermînê": "nsubj", "pirtûk": "obj"}),
    ("Min cil şûştin.", {"Min": "nsubj", "cil": "obj"}),
    ("Jinê nanê germ xwar.", {"Jinê": "nsubj", "nanê": "obj", "germ": "amod"}),
    ("Mirovê baş hat.", {"Mirovê": "nsubj", "baş": "amod"}),
])
def test_kmr_roles_follow_the_alignment(sentence, roles):
    p = parse(sentence, lang="kmr")
    assert {w.text: w.deprel for w in p.tokens if w.text in roles} == roles


@pytest.mark.parametrize("word", ["قوتابخانە", "نەخۆشخانە", "کتێبخانە", "چاپخانە", "چایخانە", "کارخانە"])
def test_xane_place_noun_stays_whole(word):
    # a derived place noun: lemma the whole word, shown as base + خانە, never stem + plural ان + ە (قوتابخ+انە)
    w = parse(f"ئەو لە {word} دەخوێنێت.", "ckb").tokens[2]
    assert (w.lemma, w.segmentation, w.gloss, w.upos) == (word, word[:-4] + "+خانە", "STEM+PLACE", "NOUN")
    assert "number" not in w.features and w.features["derivation"] == "place"


def test_xane_place_noun_with_definite():
    w = parse("نەخۆشەکە لە نەخۆشخانەکە بوو.", "ckb").tokens[2]
    assert (w.lemma, w.segmentation) == ("نەخۆشخانە", "نەخۆش+خانە+کە")


@pytest.mark.parametrize("sentence, host, segmentation, person", [
    ("کوڕەکە کتێبێکی نوێی لە قوتابخانە خوێندەوە.", "نوێی", "نوێ+ی", "3sg"),  # end of the object phrase
    ("کوڕەکە کتێبەکەی خوێندەوە.", "کتێبەکەی", "کتێب+ەکە+ی", "3sg"),
    ("من نانم خوارد.", "نانم", "نان+م", "1sg"),
    ("نانم خوارد.", "نانم", "نان+م", "1sg"),
    ("ئەوم بینی.", "ئەوم", "ئەو+م", "1sg"),
    ("قوتابییەکان کتێبەکانیان کڕی.", "کتێبەکانیان", "کتێب+ەکان+یان", "3pl"),
])
def test_sorani_agent_clitic_on_the_verb_phrase(sentence, host, segmentation, person):
    w = next(t for t in parse(sentence, "ckb").tokens if t.text == host)
    assert (w.segmentation, w.features.get("enclitic"), w.features.get("clitic")) == (segmentation, person, "agent")
    assert "agent clitic" in w.detail


def test_ezafe_before_the_agent_clitic_is_only_ezafe():
    ws = parse("کوڕەکە کتێبێکی نوێی لە قوتابخانە خوێندەوە.", "ckb").tokens
    assert ws[1].features["enclitic"] == "ezafe" and ws[1].gloss == "STEM+INDEF+EZ"
    assert (ws[2].upos, ws[2].deprel, ws[2].head) == ("ADJ", "amod", 2)


def test_no_agent_clitic_in_the_present():
    ws = parse("ئەو لە قوتابخانە دەخوێنێت.", "ckb").tokens
    assert not any(w.features.get("clitic") == "agent" for w in ws)


@pytest.mark.parametrize("sentence", [
    "کوڕەکە لە قوتابخانە کتێبەکەی خوێندەوە.",  # the neutral order: the clitic skips the prepositional phrase
    "کوڕەکە کتێبەکەی لە قوتابخانە خوێندەوە.",  # object fronted
])
def test_agent_clitic_with_a_prepositional_phrase(sentence):
    w = next(t for t in parse(sentence, "ckb").tokens if t.text == "کتێبەکەی")
    assert (w.deprel, w.features.get("clitic"), w.features.get("enclitic")) == ("obj", "agent", "3sg")


@pytest.mark.parametrize("sentence, part, rel", [
    ("کارم کرد.", "کار+م", "compound:lvc"),  # the clitic on the noun of a compound verb
    ("هەڵم گرت.", "هەڵ+م", "compound:prt"),  # the clitic on a preverb
])
def test_agent_clitic_on_the_first_part_of_the_verb(sentence, part, rel):
    w = parse(sentence, "ckb").tokens[0]
    assert (w.segmentation, w.deprel, w.features.get("clitic"), w.features.get("enclitic")) == (part, rel, "agent", "1sg")


def test_light_verb_compound_and_its_object():
    assert rels("من کار دەکەم.")[1] == ("کار", "compound:lvc", 3)
    # ئەو کارە: a demonstrative phrase is the object, and a noun cannot be the subject of 1sg دەکەم
    assert rels("ئەو کارە دەکەم.")[:2] == [("ئەو", "det", 2), ("کارە", "obj", 3)]


@pytest.mark.parametrize("sentence, word, upos, rel", [
    ("پیاوێکی باش هات.", "باش", "ADJ", "amod"),
    ("کتێبێکی گەورەتر دەخوێنم.", "گەورەتر", "ADJ", "amod"),
    ("پیاوێکی هەولێر هات.", "هەولێر", "NOUN", "nmod"),  # a place name, not an adjective
])
def test_modifier_after_the_ezafe(sentence, word, upos, rel):
    w = next(t for t in parse(sentence, "ckb").tokens if t.text == word)
    assert (w.upos, w.deprel) == (upos, rel)


@pytest.mark.parametrize("sentence", ["قوتابی هات.", "قوتابی کتێبی خوێندەوە."])
def test_stem_final_i_is_not_split(sentence):
    w = parse(sentence, "ckb").tokens[0]
    assert (w.segmentation, w.deprel) == ("قوتابی", "nsubj")


@pytest.mark.parametrize("sentence", ["نانەکە خورا.", "کوڕەکە هات.", "قوتابی هات.", "ماسییەکە مرد."])
def test_no_agent_clitic_with_passive_or_intransitive_past(sentence):
    assert not any(w.features.get("clitic") == "agent" for w in parse(sentence, "ckb").tokens)


def test_two_clitics_on_the_verb_3sg_agent_last():
    # بینی+م+ی: the 3sg agent ی stands last, so it means "he/she saw me"
    v = parse("بینیمی.", "ckb").tokens[0]
    assert (v.features.get("agent"), v.features.get("object")) == ("3sg", "1sg")


def test_sorani_demonstrative_is_not_a_verb():
    t = parse("ئەمانە باشن.").tokens
    assert (t[0].upos, t[0].deprel) == ("PRON", "nsubj")
    assert (t[1].upos, t[1].deprel) == ("ADJ", "root")


@pytest.mark.parametrize("order, text, agent", [
    ("agent_last", "گرتمیان.", "3pl"), ("both", "گرتمیان.", "3pl"), ("agent_first", "گرتیانم.", "3pl"), ("agent_last_3sg", "گرتیانم.", "3pl"),
])
def test_parse_person_order(order, text, agent):
    w = parse(text, "ckb", order).tokens[0]
    assert w.features["agent"] == agent


@pytest.mark.parametrize("text, upos", [("ناردنی.", "VERB"), ("باوکم ناردنی.", "VERB"), ("ناردنی پەیام گرنگە.", "NOUN")])
def test_n_object_verb_at_clause_end(text, upos):
    w = next(w for w in parse(text, "ckb").tokens if w.text == "ناردنی")
    assert w.upos == upos


@pytest.mark.parametrize("sentence, noun", [
    ("هانی دا.", "هانی"), ("گوێم دا.", "گوێم"), ("ئاگادار بووم.", "ئاگادار"), ("وێنەم گرت.", "وێنەم"),
    ("جگەرەم کێشا.", "جگەرەم"), ("بەکارم هێنا.", "بەکارم"), ("دەستم پێ کرد.", "دەستم"), ("کارم کرد.", "کارم"),
])
def test_sorani_light_verb_compounds(sentence, noun):
    assert {w: r for w, r, _ in rels(sentence)}[noun] == "compound:lvc"


@pytest.mark.parametrize("sentence, word, rel", [
    ("نانم دا.", "نانم", "obj"), ("پارە دەدەم.", "پارە", "obj"), ("هەڵم گرت.", "هەڵم", "compound:prt"),
])
def test_sorani_not_light_verb_compounds(sentence, word, rel):
    assert {w: r for w, r, _ in rels(sentence)}[word] == rel


def test_sorani_unwritten_ezafe_before_adjective():
    assert {w: r for w, r, _ in rels("قوتابی باش هات.")}["باش"] == "amod"
    assert {w: r for w, r, _ in rels("قوتابی هات.")}["قوتابی"] == "nsubj"


@pytest.mark.parametrize("sentence", ["darê mezin hat.", "darî mezin hat.", "kurî baş hat."])
def test_kmr_ezafe_adjective_including_badini(sentence):
    t = parse(sentence, "kmr").tokens
    assert (t[1].upos, t[1].deprel, t[1].head) == ("ADJ", "amod", 1)


# CoNLL-U output and the UD split-clitic mode
def _conllu_rows(text, split=True):
    rows = [r.split("\t") for r in parse(text).to_conllu(split).splitlines() if r and not r.startswith("#")]
    assert all(len(r) == 10 for r in rows)
    return rows


@pytest.mark.parametrize("text, rng, words", [
    ("کتێبەکەم لە ماڵەوەیە.", "1-2", [("کتێبەکە", "NOUN", "4", "nsubj"), ("م", "PRON", "1", "nmod:poss")]),
    ("نانم خوارد.", "1-2", [("نان", "NOUN", "3", "obj"), ("م", "PRON", "3", "nsubj")]),
    ("هەڵم گرت.", "1-2", [("هەڵ", "PART", "3", "compound:prt"), ("م", "PRON", "3", "nsubj")]),
    ("لێم پرسی.", "1-2", [("لێ", "ADP", "2", "case"), ("م", "PRON", "3", "obl")]),
    ("دەتبینم.", "1-2", [("دەبینم", "VERB", "0", "root"), ("ت", "PRON", "1", "obj")]),
    ("ئەو باشە.", "2-3", [("باش", "ADJ", "0", "root"), ("ە", "AUX", "2", "cop")]),
])
def test_split_clitics(text, rng, words):
    rows = _conllu_rows(text)
    i = [r[0] for r in rows].index(rng)
    assert [(r[1], r[3], r[6], r[7]) for r in rows[i + 1 : i + 1 + len(words)]] == words


def test_conllu_plain_and_kurmanji():
    rows = _conllu_rows("کتێبەکەم لە ماڵەوەیە.", split=False)
    assert [r[0] for r in rows] == ["1", "2", "3", "4"] and rows[2][9] == "Gloss=STEM+COP.3SG|SpaceAfter=No"
    kmr = parse("Kurê min hat.")
    assert kmr.to_conllu(True) == kmr.to_conllu(False)
    assert "|" not in _conllu_rows("Kurê min hat.")[0][9].split("Gloss=")[1]  # EZ.M|OBL.F is escaped


@pytest.mark.parametrize("text, verb, clitic", [
    ("خواردم.", "خوارد", "م"), ("نەمخوارد.", "نەخوارد", "م"), ("خواردوومە.", "خواردووە", "م"),
    ("هەڵمگرت.", "هەڵگرت", "م"), ("گرتمی.", "گرتم", "ی"), ("گرتیانم.", "گرتم", "یان"), ("بینیمیت.", "بینییت", "م"),
])
def test_split_verb_agent(text, verb, clitic):
    rows = _conllu_rows(text)
    assert rows[0][0] == "1-2" and [(r[1], r[3], r[6], r[7]) for r in rows[1:3]] == [(verb, "VERB", "0", "root"), (clitic, "PRON", "1", "nsubj")]


@pytest.mark.parametrize("text", ["هاتم.", "دەخۆم.", "خواردم."])
def test_verb_endings_kept(text):
    rows = [r.split("\t") for r in parse(text).to_conllu(True, "pronoun" if text != "خواردم." else "agreement").splitlines() if r[:1].isdigit()]
    assert [r[0] for r in rows] == ["1", "2"]  # agreement endings, or agent_clitic="agreement"


@pytest.mark.parametrize("text", ["من گرتم.", "من نانم خوارد.", "کوڕەکە نانی خوارد."])
def test_doubled_agent_clitic_is_expl(text):
    rows = _conllu_rows(text)
    assert [r[1] for r in rows if r[7] == "nsubj"] == [text.split()[0]]  # one subject per verb
    assert [r[3] for r in rows if r[7] == "expl"] == ["PRON"]
    assert "expl" not in {r[7] for r in _conllu_rows("نانم خوارد.")}  # no free subject: the clitic is nsubj


@pytest.mark.parametrize("text", ["من نانم خوارد.", "خواردم.", "کتێبەکەم خوارد.", "من گرتمی."])
def test_agent_clitic_as_agreement(text):
    rows = [r.split("\t") for r in parse(text).to_conllu(True, "agreement").splitlines() if r[:1].isdigit()]
    assert not any("-" in r[0] for r in rows) and "expl" not in {r[7] for r in rows}
    assert [r[7] for r in rows].count("nsubj") == (1 if text.startswith("من") else 0)


def test_agent_clitic_agreement_keeps_other_splits():
    rows = [r.split("\t") for r in parse("کتێبەکەم لە ماڵەوەیە.").to_conllu(True, "agreement").splitlines() if r[:1].isdigit()]
    assert {"nmod:poss", "cop"} <= {r[7] for r in rows}


def test_agent_clitic_bad_value():
    with pytest.raises(ValueError):
        parse("خواردم.").to_conllu(True, "both")
