---
name: kurdish-sentence-structure
description: Show how the words of a Central Kurdish (Sorani) or Northern Kurdish (Kurmanji) sentence depend on each other: the head and Universal Dependencies relation of each word, word order, split-ergative alignment and a plain-language explanation of each word. Use for sentence diagrams, grammar explanations, finding subjects and objects, or teaching Kurdish syntax.
---

# kurdish-sentence-structure

Show how the words of a Central Kurdish (Sorani) or Northern Kurdish (Kurmanji) sentence depend on each other: the head and Universal Dependencies relation of each word, word order, split-ergative alignment and a plain-language explanation of each word. Use for sentence diagrams, grammar explanations, finding subjects and objects, or teaching Kurdish syntax.

Full explanation: [docs/22-sentence-structure.md](../../docs/22-sentence-structure.md). Each word carries `relation_terms` and `pos_terms`, its relation and word class in English, Kurmanji and Sorani. Try it as a clickable diagram in the [playground](https://kanilabs.github.io/zimankit/playground.html).

## Commands

```bash
python -m zimankit parse "Min pirtûka nû li dibistanê xwend."      # id, word, lemma, upos, head, relation
python -m zimankit parse --json "ئەو پیاوە باشە."                  # also morphology, explanations, word order, alignment
python -m zimankit parse --conllu "ئەو پیاوە باشە."                # CoNLL-U
python -m zimankit parse --split-clitics "من نانم خوارد."           # CoNLL-U, Sorani clitics as multiword tokens
python -m zimankit parse "من نانم خوارد." --agent-clitic agreement  # the agent clitic as agreement: not split
python -m zimankit parse "گرتیانم." --person-order agent_first       # contested order of two person markers
```

## Python

```python
from zimankit import parse

p = parse("Min pirtûk xwend.")
[(w.text, w.deprel, w.head) for w in p.tokens]  # [('Min', 'nsubj', 3), ('pirtûk', 'obj', 3), ('xwend', 'root', 0), ('.', 'punct', 3)]
p.order                                         # 'subject object verb'
p.alignment["alignment"]                        # 'ergative' (Kurmanji only)
p.tokens[0].explanation                         # the role, position and form in plain language
p.to_conllu(split_clitics=True, agent_clitic="pronoun")  # or "agreement"
parse("Navê min Rojdae.").correction            # 'Navê min Rojda ye.' (Kurmanji: see p.issues)
```

## Rules to apply

1. The finite verb is the root. With a copula (Kurmanji *e*, Sorani -ە / -یە) the predicate is the root. In "V1 û V2" the first verb is the root and the second is its `conj`.
2. Adpositions (`case`) depend on the noun they mark, and that noun is `obl` of the verb.
3. A word after an ezafe-marked noun depends on that noun: `amod` for known adjectives, `nmod:poss` for pronouns, otherwise `nmod`.
4. Kurmanji past transitive: the oblique word is the subject (the agent), the direct word is the object, and the verb agrees with the object. Otherwise the direct word is the subject.
5. Sorani present: the first free nominal is the subject and, with a transitive verb, the second is the object. Sorani past transitive with a bare verb: the last nominal hosts the agent clitic and is the object (نانم خوارد).
6. A nominal after the verb is `obl`, typically a goal (*Ez diçim malê*).
7. Contested Sorani points are options, not rules: never pick one silently. The order of two person markers on a past verb is `person_order` (`both` by default). Whether the agent clitic of a past verb is a pronoun or the verb's agreement with the agent is `agent_clitic`. With `pronoun` (the default), من نانم خوارد gives نان + م, with من as `nsubj` and the clitic as `expl`. With `agreement`, نانم stays one word. When the choice changes your answer, show both readings and let the user choose.

## Checklist

- [ ] Input normalised with the dialect's orthography skill first
- [ ] `notes` read: it says when no verb was recognised or a clause was left unclassified, and gives Sorani agreement warnings
- [ ] `issues` read (Kurmanji): possible copula and agreement mistakes, each with a `replacement`; when an issue has an `alternative`, show both readings
- [ ] Treated as approximate for complex sentences: the analysis is rule-based, not a trained parser
- [ ] Not relied on for Sorani compound verbs outside the core list, which are read word by word
- [ ] No source names or file paths in anything you output
