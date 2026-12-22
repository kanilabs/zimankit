<!-- nav:top -->
[← References and further reading](21-references.md) · [⌂ Contents](00-index.md) · [The Central Kurdish written standard →](23-ckb-written-standard.md)
<!-- nav:top -->

# Sentence structure

**On this page:** [Command line](#command-line) · [Python](#python) · [CoNLL-U and split clitics](#conll-u-and-split-clitics) · [Relations](#relations) · [How the rules work](#how-the-rules-work) · [Limits](#limits)

`zimankit parse` shows how the words of a sentence depend on each other. Every word gets a **head**, the word it depends on, and a **relation** to that head. The labels are those of [Universal Dependencies](https://universaldependencies.org/u/dep/).

It is a set of rules over zimankit's morphology, not a trained parser. It is reliable for simple clauses and approximate for complex ones. See [Limits](#limits).

<p align="center"><a href="https://kanilabs.github.io/zimankit/playground.html"><img src="../assets/brand/screenshots/website-sentence-word.png" width="760" alt="a Kurmanji sentence drawn as coloured arrows between its words, with one word selected and explained"></a></p>

The [playground](https://kanilabs.github.io/zimankit/playground.html) draws the result as a diagram. Type a sentence or pick one of the examples, which are grouped by topic (everyday sentences, the copula, the past tense, places and possession, and Kurmanji mistakes to fix), each with its translation. The language is detected from the script unless you choose Kurmanji or Sorani, and the Sorani person-marker option appears only for Sorani. The **Labels** buttons above the diagram name each relation and word class in English, Kurmanji, Sorani or any combination of them, each language in its own colour; English alone is the default, and the choice is kept in your browser. Click a word, an arrow or a colour to see its role, position, form and what depends on it, with links to the lessons that explain it. "Show all", Escape or a click on the empty part of the diagram clears the selection. You can also choose the colours, and export the diagram as PNG, JPG, SVG or PDF in standard social media sizes.

## Command line

```
$ zimankit parse "Min pirtûka nû li dibistanê xwend."
1	Min	min	PRON	6	nsubj
2	pirtûka	pirtûk	NOUN	6	obj
3	nû	nû	ADJ	2	amod
4	li	li	ADP	5	case
5	dibistanê	dibistan	NOUN	6	obl
6	xwend	xwendin	VERB	0	root
7	.	.	PUNCT	6	punct
```

The columns are position, word, dictionary form, word class, head (0 for the root) and relation. Use `--lang ckb` or `--lang kmr` to override the language, which is otherwise detected from the script (text with no letters, such as `١٢٪`, goes by its digits). `--json` prints everything below.

## Python

```python
from zimankit import parse

p = parse("Min tu dîtim.")
p.lang                      # 'kmr'
p.order                     # 'subject object verb'
p.alignment["alignment"]    # 'ergative'
p.alignment["agreement_ok"] # False
p.notes                     # what the rules were unsure about
p.issues                    # Kurmanji: possible mistakes, each with a suggested fix
p.correction                # 'Min tu dîtî.': the sentence with every fix applied

w = p.tokens[0]
w.text, w.lemma, w.upos     # ('Min', 'min', 'PRON')
w.head, w.deprel            # (3, 'nsubj')
w.relation, w.kurdish       # ('subject', 'kirde'): the Kurdish term in the sentence's language
w.relation_terms            # {'en': 'subject', 'kmr': 'kirde', 'ckb': 'بکەر'}
w.pos_terms                 # {'en': 'pronoun', 'kmr': 'cînav', 'ckb': 'جێناو'}
w.segmentation, w.gloss     # the word's parts and their tags
w.features                  # {'person': '1sg', 'case': 'obl'}
w.position, w.detail        # where it stands, and what its form says
w.explanation               # all of it as one text
```

Sorani `parse()` also takes `person_order="both"|"agent_last"|"agent_first"|"agent_last_3sg"` (CLI `--person-order`), which settles the contested order of two person markers on a past verb (`گرتمی` or `گرتیم` *he caught me*): see [chapter 10](10-ckb-verbs.md#two-person-markers-on-one-verb).

`p.to_dict()` gives the same as plain data. The code is in [`zimankit/dependency.py`](../zimankit/dependency.py).

## CoNLL-U and split clitics

`parse --conllu` (Python: `p.to_conllu()`) prints the parse in [CoNLL-U](https://universaldependencies.org/format.html), one word per line, with UD features where zimankit's features have a UD equivalent and the gloss in the last column.

In Sorani one written word often holds two syntactic words: a noun and its possessor clitic (کتێبەکە+م), a noun and the agent of the verb (نان+م خوارد), or a predicate and the copula (ماڵەوە+یە). UD treebanks split these into a **multiword token**: a range line with the written form, then one line per word. `parse --split-clitics` (Python: `p.to_conllu(split_clitics=True)`) does this:

```
$ zimankit parse "کتێبەکەم لە ماڵەوەیە." --split-clitics
# text = کتێبەکەم لە ماڵەوەیە.
# lang = ckb
1-2	کتێبەکەم	_	_	_	_	_	_	_	_
1	کتێبەکە	کتێب	NOUN	_	Definite=Def|Number=Sing	4	nsubj	_	Gloss=STEM+DEF.SG
2	م	من	PRON	_	Number=Sing|Person=1|PronType=Prs	1	nmod:poss	_	Gloss=1SG
3	لە	لە	ADP	_	_	4	case	_	Gloss=STEM
4-5	ماڵەوەیە	_	_	_	_	_	_	_	SpaceAfter=No
4	ماڵەوە	ماڵەوە	NOUN	_	_	0	root	_	Gloss=STEM
5	یە	بوون	AUX	_	Number=Sing|Person=3	4	cop	_	Gloss=COP.3SG
6	.	.	PUNCT	_	_	4	punct	_	_
```

| written word | split into | relation of the clitic |
|---|---|---|
| کتێبەکەم | کتێبەکە + م | `nmod:poss` of the noun |
| نانم خوارد | نان + م | `nsubj` of the verb (the agent clitic) |
| هەڵم گرت, نوێی (کتێبێکی نوێی خوێندەوە) | هەڵ + م, نوێ + ی | `nsubj` of the verb |
| لێم پرسی | لێ + م | the pronoun is `obl`; لێ becomes its `case` |
| ماڵەوەیە, باشن | ماڵەوە + یە, باش + ن | `cop` (AUX, lemma بوون) |
| دەتبینم, هەڵیدەگرم, بیبە | دەبینم + ت, هەڵدەگرم + ی, ببە + ی | `obj` of the verb |
| خواردم, نەمخوارد, گرتمی | خوارد + م, نەخوارد + م, گرتم + ی | `nsubj` of the verb (the agent) |
| من نانم خوارد, کوڕەکە نانی خوارد | نان + م, نان + ی | `expl` of the verb: the free subject (من, کوڕەکە) is `nsubj` (see [the agent clitic](#the-agent-clitic-pronoun-or-agreement)) |

The pronoun's lemma is the free pronoun (م → من, یان → ئەوان). The object endings of a past verb (م یت ین ن in گرتمی, بینیمیت) and the person endings of present and intransitive verbs (دەخۆم, هاتم) are agreement and stay on the verb. An ambiguous ending (پێی: clitic or ezafe) is left whole. Kurmanji has no person clitics: the agent of a past verb is a free oblique word (*min* in *Min nan xwar*), so its output is the same with or without these options.

### The agent clitic: pronoun or agreement?

This is a puzzle, so zimankit gives you the choice. In من نانم خوارد *I ate bread*, both من and the clitic م name the agent. The Kurdish grammars describe the clitic in two ways:

| `--agent-clitic` | What the clitic is | Source | من نانم خوارد | نانم خوارد | خواردم |
|---|---|---|---|---|---|
| `pronoun` (default) | a pronoun that refers back to the agent | *Kurdî polî 9*: "ئەو جێناوە لکاوەی کە بۆ بکەر دەگەڕێتەوە" (the clitic that refers back to the agent) | من `nsubj`, نان + م, م `expl` | نان + م, م `nsubj` | خوارد + م, م `nsubj` |
| `agreement` | the verb's agreement with the agent | Wirya Omer Amin, *Rêzmanî kar*: set 1 does "ئەرکی ڕێکەوتن (بکەری)", agreement with the agent. *Pitokekanî zimanewanî*: after the agreement rule the free subject may be deleted ("یاسای بکەر لادان", subject NP deletion). | من `nsubj`, نانم one word | نانم one word, no subject word | خواردم one word, like هاتم |

- **pronoun:** the clitic is a word of its own, so it is split. When the clause also has a free subject, the free word is the subject. The clitic only refers back to it, and is labelled `expl`, so a verb never has two subjects. On its own (نانم خوارد, خواردم) the clitic is the subject.
- **agreement:** the clitic belongs to the verb's inflection, like the endings of هاتم and دەخۆم, even when it sits on another word (نانم). It is never split, and the free subject, if any, is the `nsubj`. Possessive, prepositional and present-tense object clitics are still split: those are pronouns in both views.

The labels (`nsubj`, `expl`) only write the choice down in CoNLL-U. The choice itself comes from the Kurdish grammars, not from UD. Python: `p.to_conllu(split_clitics=True, agent_clitic="agreement")`. If you know other grammars that take a side, please [open an issue](https://github.com/kanilabs/zimankit/issues).

In the [playground](https://kanilabs.github.io/zimankit/playground.html), open **CoNLL-U** under the diagram to see the same output for the sentence you typed. "Split Sorani clitics" is `--split-clitics`, the "Agent clitic" menu is `--agent-clitic`, and "Download .conllu" saves the file.

## Relations

| label | name | meaning | example |
|---|---|---|---|
| `root` | main verb, or predicate | the head of the sentence | **xwend** |
| `nsubj` | subject | who or what does the action, or is described | **Min** pirtûk xwend |
| `nsubj:pass` | passive subject (جێگری بکەر) | what a Sorani passive verb is about | **نامەکە** نێردرا |
| `obj` | object | what the action is done to | Min **pirtûk** xwend |
| `obl` | oblique | a place, time, goal or other circumstance | li **dibistanê** |
| `case` | adposition | a preposition or postposition that marks its noun | **li** dibistanê |
| `amod` | adjective modifier | a known adjective joined by ezafe | کتێبێکی **نوێ** |
| `nmod` | noun modifier | a word joined by ezafe: an attribute or a possessor | pirtûka **nû** |
| `nmod:poss` | possessor | a pronoun joined by ezafe | jina **min** |
| `det` | determiner | a demonstrative or similar word | **ئەو** پیاوە |
| `nummod` | number | a number that counts the noun | |
| `advmod` | adverb | a word that modifies the action | **زۆر** باشە |
| `aux` | auxiliary | a helping verb | |
| `cop` | copula | the verb "to be" | Ew baş **e** |
| `cc` | conjunction | a word that links two parts | Ez **û** tu |
| `conj` | conjunct | a word linked to an earlier word of the same kind | Ez û **tu** |
| `mark` | subordinator | a word that introduces a subordinate clause | |
| `punct` | punctuation | punctuation, attached to the root | |
| `advcl` | adverbial clause | a Sorani clause of time, reason or condition | کە بەهار **هات**، دەچم |
| `ccomp` | object clause | a Sorani clause after a verb of saying, knowing or deciding | زانیم کە **هات** |
| `acl:relcl` | relative clause | a Sorani clause that describes the noun before it | پیاوەکەی کە نانی **خوارد** |
| `compound:prt` | verb part | the first part of a Sorani verb written apart | **هەڵم** گرت |
| `compound:lvc` | compound verb part (کاری لێکدراو) | the noun or adjective of a Sorani light-verb compound: any bare noun with کردن, listed ones with دان, بوون, گرتن, کێشان, هێنان, خستن | **کار** دەکەم, **وێنە**م گرت, **بەکار**م هێنا |
| `dep` | other | a word the rules could not classify | |

## How the rules work

1. **Choose the reading of each word.** The morphology offers several readings, and context picks one: the oblique after a preposition (*li dibistan+ê*), the ezafe before a modifier (*pirtûk+a nû*). Among fitting readings, those without derivational suffixes come first (*dibistan+ê*, not *dib+istan+ê*).
2. **Sorani endings.** Three endings are read from context: the goal -ە on a verb (دەچم+ە, called ئامرازی پەیوەندی in school grammars), the -ە that completes a demonstrative (ئەو پیاو+ە), and the copula -ە / -یە on the predicate (باش+ە).
3. **Find the root.** It is the finite verb. With a copula it is the predicate. In coordinated verbs (*xwar û çû*) it is the first verb, and the later ones are its conjuncts.
4. **Attach the small words.** Adpositions attach to their noun, which becomes `obl`. Stacked prepositions (*ji bo te*) both attach to the same noun. Determiners and numbers attach to the noun after them.
5. **Follow the ezafe.** The word after an ezafe-marked noun depends on that noun.
6. **Find the core arguments**, clause by clause, among the nominals still free before the verb:
   - **Kurmanji, past transitive (ergative):** the oblique word is the subject and the direct word is the object. See [chapter 14](14-kmr-verbs-ergativity.md).
   - **Kurmanji, otherwise:** the direct word is the subject, and with a transitive verb the next word is the object.
   - **Sorani, present:** the first word is the subject, and with a transitive verb the second is the object.
   - **Sorani, present:** a noun is third person, so it is not the subject of a first or second person verb (*ئەو کارە دەکەم*: کارە is the object).
   - **Sorani, past transitive with a bare verb:** the agent clitic closes the first phrase of the verb phrase, and that phrase is the object (*نانم خوارد*, *کوڕەکە کتێبێکی نوێی خوێندەوە*). The clitic gets `clitic=agent`, its person in `enclitic`, and the gloss `A.1SG`, `A.3SG`…; an ezafe ی before it is only the ezafe (`enclitic=ezafe`). A prepositional phrase before the object does not take it (*کوڕەکە لە قوتابخانە کتێبەکەی خوێندەوە*), and an overt subject is skipped. On the first part of a split verb the clitic is marked the same way (*هەڵ+م گرت*).
   - **Sorani compound verbs:** a bare noun right before کردن, with or without the agent clitic, is `compound:lvc` (*کار دەکەم*, *کارم کرد*). A noun with a determiner or a definite ending stays the object (*ئەو کارە دەکەم*). With دان, بوون, گرتن, کێشان, هێنان and خستن only listed nouns form a compound (*هانی دا*, *گوێم دا*, *ئاگادار بووم*, *وێنەم گرت*, *جگەرەم کێشا*, *دوا خستن*), because their other bare nouns are objects or predicates (*پارە دەدەم*, *نانم دا*, *مامۆستا بوو*). The noun part of a split verb is `compound:lvc` too (*بەکارم هێنا*, *دەستم پێ کرد*); a preverb is `compound:prt` (*هەڵم گرت*, پێ). The label is UD's `compound:lvc`, as in the Darbest Sorani treebank.
7. **Attach the rest.** Other nominals become `obl`, including those after the verb (*Ez diçim malê*). Adverbs, conjunctions and subordinators attach to their clause's verb.

For Kurmanji, the agreement check is the same as `zimankit ergativity`. A plural verb with coordinated arguments (*Ez û tu diçin*) is not reported as an error.

### Kurmanji mistakes and their fix

For Kurmanji, `parse` lists possible mistakes in `issues`, each with the text it covers (`found`, token ids `start` and `end`), a `replacement`, a `message`, and sometimes a second reading (`alternative`, `alternative_sentence`). `correction` is the sentence with every replacement applied. The plain CLI output adds them as `# possible mistake:` and `# did you mean:` lines, and the playground shows them above the diagram, with a button that analyses the corrected sentence. The code is in [`zimankit/skills_kmr/checks.py`](../zimankit/skills_kmr/checks.py).

The present copula “is” is a separate word, and its form depends on the person and on how the word before it ends:

| person | after a consonant | after a vowel |
|---|---|---|
| 1sg | *Ez dilêr **im*** | *Ez mamoste **me*** |
| 2sg | *Tu dilêr **î*** | *Tu mamoste **yî*** |
| 3sg | *Ew dilêr **e*** | *Navê min Rojda **ye*** |
| plural | *Em dilêr **in*** | *Em mamoste **ne*** |

| sentence | suggestion | why |
|---|---|---|
| *Navê min Rojdae.* | *Navê min Rojda ye.* | after a vowel the copula is *ye*, written apart |
| *Navê min rojda e.* | *Navê min rojda ye.* | the same, written apart |
| *Navê min dilêr ye.* | *Navê min dilêr e.* | after a consonant the copula is *e* |
| *Ew başe.* | *Ew baş e.* | the copula joined to a known word |
| *Navê min dilêre.* | *dilêr e*, or *dilêre ye* | an unknown word: *dilêr* + *e*, or a word *dilêre* without the copula |
| *Navê min Rojda.* | *Navê min Rojda ye.* | no verb and no copula |
| *Ez baş e.* | *Ez baş im.* | the copula agrees with the subject pronoun |
| *Min tu dîtim.* | *Min tu dîtî.* | the ergative verb agrees with the object *tu* |
| *Ez te dibîne.* | *Ez te dibînim.* | the present verb agrees with the subject *Ez* |

In a sentence with no verb, a final *me* or *ne* after a word ending in a vowel is the copula (*Ez mamoste me*, *Em mamoste ne*), not the pronoun or the negation, unless that word has the ezafe (*Ev pirtûka me*: “our book”).

For Sorani, `parse` adds a warning to `notes` (shown with `--json` and in the playground) when a clause looks wrong. They are warnings, not verdicts, and appear only when the words needed to judge are there:

| sentence | warning |
|---|---|
| من نان خوارد | a past transitive verb with no agent clitic (نانم خوارد) |
| نان خواردم | the agent clitic is on the verb although an object comes before it (نانم خوارد) |
| من دەچیت | the subject is 1st person and the verb 2nd person |
| پیاوەکە دەچن | a singular subject with a plural verb; common usage, so it is worded as a note on usage |

## Limits

- **Kurmanji mistakes.** Only the copula and verb agreement are checked, in sentences of one clause. Without the lexicon the check cannot tell whether a word such as *dilêre* is *dilêr* + *e* or a whole word, so it offers both. A sentence with no copula (*Roj baş.*, a greeting or a heading) is reported as missing one. The subject's person is known only from a pronoun; a noun subject allows the third person singular or plural.

- **Unknown words.** The parser runs without the lexicon, so an unknown verb can be read as a noun, and adjectives often have the word class `NOUN`. A short list of common adjectives (Kurmanji *baş, nû, mezin…*; Sorani باش, نوێ, گەورە…) and, for Sorani, the degree endings -تر/-ترین make `amod`; any other word after the ezafe stays `nmod`, so a place name is not taken for an adjective (پیاوێکی **هەولێر**). See [chapter 9](09-ckb-morphology.md#without-a-lexicon).
- **Several clauses.** Coordinated verbs are handled. Sorani clauses opened by a subordinator are classified, but a relative clause with no کە (پیاوەکەی دوێنێ دیتت) is not recognised. Kurmanji subordinate clauses (*ku*) are attached without being classified, and `notes` says so.
- **Free word order.** A Sorani subject pronoun is found by its person, wherever it stands (نان من دەخۆم). With nouns only, the rule relies on order, so an object placed before the subject is read wrongly unless other marks decide it.
- **Dropped subjects.** Kurdish often leaves out the subject. The verb ending and the Sorani person clitics show it, but no word is added to the structure.

- **Sorani gaps.** The parser knows the core verbs only, so a compound verb outside that list (تێک دەچم) is read word by word, and the noun of `دەستم لێ دا` is labelled `obj`. کردن takes any bare noun as `compound:lvc`; the other light verbs only take the listed nouns. A definite adjective phrase is recognised only without a transitive verb (پیاوە باشەکە هات), because before one it could be a subject and an object (قوتابخانە کتێبەکەی نارد). `notes` gives Sorani agreement warnings: no agent in a past transitive (من نان خوارد), a clitic on an intransitive (هاتمان), a pronoun that disagrees with the verb (من دەچیت), and a plural verb after a singular definite subject (پیاوەکە دەچن), which is worded as usage because no grammar checked states a rule. See [chapter 23](23-ckb-written-standard.md#not-implemented-yet).

If a simple sentence gets a wrong structure, please [open an issue](https://github.com/kanilabs/zimankit/issues) with the sentence.

<!-- nav:bottom -->
---
[← References and further reading](21-references.md) · [⌂ Contents](00-index.md) · [The Central Kurdish written standard →](23-ckb-written-standard.md)
<!-- nav:bottom -->
