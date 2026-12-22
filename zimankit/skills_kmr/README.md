# skills_kmr — Northern Kurdish (Kurmanji)

| module | what it does | docs |
|---|---|---|
| `orthography.py` | look-alike folding, Kurdish-safe casing, validation | [11](../../docs/11-kmr-orthography.md) |
| `phonology_ipa.py` | Latin → IPA, broad and narrow | [12](../../docs/12-kmr-phonology-ipa.md) |
| `morphology.py` | gender / case / ezafe analyzer + verb lookup | [13](../../docs/13-kmr-morphology.md) |
| `verbs.py` | stems, paradigm generator, form index | [14](../../docs/14-kmr-verbs-ergativity.md) |
| `syntax.py` | split-ergativity / agreement detector | [14](../../docs/14-kmr-verbs-ergativity.md) |
| `checks.py` | possible mistakes with a suggested fix: the copula (*rojdae* → *rojda ye*) and verb agreement, shown in the `issues` of `parse` | [22](../../docs/22-sentence-structure.md) |
| `translit.py` | Latin → Kurdish Arabic script | [15](../../docs/15-transliteration.md) |
| `config.toml` | dialect profile defaults | |
