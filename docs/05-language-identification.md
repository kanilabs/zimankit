<!-- nav:top -->
[← Unicode and shared normalization](04-unicode-normalization.md) · [⌂ Contents](00-index.md) · [Tokenization →](06-tokenization.md)
<!-- nav:top -->

# Language identification

**On this page:** [Method (`shared_utils/lid.py`)](#method-shared_utilslidpy) · [Measured on the full training corpora (blocks of ~2 kB, `cache/corpus_stats.json`)](#measured-on-the-full-training-corpora-blocks-of-2-kb-cachecorpus_statsjson) · [Other Kurdish varieties](#other-kurdish-varieties)

Script is not language. The Arabic-script news data used for training contains **Gurani/Hawrami** sections, the Latin-script data contains whole sections of **Zazaki** — both are closely related varieties, counted by many speakers as part of Kurdish, that share most letters with Sorani and Kurmanji but have their own grammar and vocabulary, and both would silently pollute a wordlist.

## Method (`shared_utils/lid.py`)

For each candidate language a profile holds

* **function words** — high-frequency, *discriminating* words (shared words such as Sorani/Hawrami `و`, `بە`, `کە` or Kurmanji/Zazaki `û`, `de`, `bi` were removed on purpose);
* **diagnostic characters** — e.g. `ۋ` (Hawrami), `ı ğ ö` (Turkish), `ł ř` (Sorani in Latin script), `ة أ إ` (Arabic);
* **regex features** — morphology that only one language has:

| lang | feature | example |
|---|---|---|
| hac | genitive `-و` after a consonant; present `مە…ۆنە` | خەڵکوو، مەکەرۆنە |
| ckb | present verbs `دە…ێت / دە…ات` | دەکات، دەڕوات |
| zza | verbal nouns `-ayîş`, infinitives `-ene` | biyayîş, kerdene |
| kmr | present `di-…im/in/e` | dibînim |

Score = (weighted hits) / tokens. The best language must beat the runner-up by a relative margin (15 %), otherwise the result is `und`. In the corpus counter an `und` block is kept only if the target language still scores highest.

## Measured on the full training corpora (blocks of ~2 kB, `cache/corpus_stats.json`)

| source category | blocks | kept | main rejections |
|---|---|---|---|
| Kurmanji news | 160 862 | 97.6 % | tur 2 846, eng 561 (quoted/boilerplate) |
| Latin-script news that is actually Zazaki | 8 032 | **0.8 %** | zza 7 902 |
| Kurmanji encyclopedia | 22 897 | 98.1 % | zza 186, eng 86, ckb 63 |
| Sorani news (section with Hawrami) | 16 502 | 92.8 % | **hac 1 110** |
| other Sorani news | 267 632 | 86.0 % | Latin-script lines (scraped JavaScript) 37 432 |
| Sorani web corpus | 81 515 | 99.8 % | — |
| Sorani encyclopedia | 54 719 | 99.4 % | — |

Mixed-script blocks are first reduced to the lines in the target script, which removes embedded JavaScript and menus from scraped pages.

```python
from zimankit.shared_utils.lid import identify
identify("Ma yew roje şima ra vat ke ziwanê ma zaf rind o").lang            # 'zza'
identify("Ez ji bajarê Amedê me û niha li Stenbolê dixwînim").lang           # 'kmr'
```

```bash
python -m zimankit lid --json < paragraphs.txt
```

Limitations: rule-based LID is reliable from about eight words up. For single words use the orthographic validators plus corpus attestation (that is what the builder does).

## Other Kurdish varieties

The Oxford Handbook of Kurdish Linguistics (2026, ch. 1) groups Kurdish into six varieties: Northern, Central and Southern Kurdish, Laki, Gorani-Hawrami and Zazaki. The [README](../README.md#kurdish-and-its-varieties) gives the book's speaker estimates. `lid.py` covers them as follows:

| variety | label | rules in `lid.py` |
|---|---|---|
| Northern Kurdish | `kmr` | full Latin-script profile |
| Central Kurdish | `ckb` | full Arabic-script profile, small Latin-script profile |
| Gorani-Hawrami | `hac` | Arabic-script profile: function words, ۋ ۊ, genitive ‑و, present مە…ۆنە |
| Zazaki | `zza` | Latin-script profile: function words, ‑ene / ‑(y)îş, plus words from Handbook ch. 6, Table 6.11 (p. 177–180) that are absent from the Kurmanji word list (çita, çiçî, nye, cinî, hawt, jew, dewe, continuative wo) |
| Southern Kurdish | `sdh` | none: the code is reserved |
| Laki | none | none |

Southern Kurdish and Laki have no profile. On ten Handbook sentences (ch. 4, ch. 7), eight came out as `ckb` and one as `fas`. The book's diagnostics are the SK plural ‑gal, 2pl ئیوە *īwa* (Laki *homa*), Laki past agent clitics and the Laki reflexive *wiž*. These markers alone would collide with Central Kurdish and Persian, so they have not been added.

<p align="center"><img src="../assets/maps/southern-kurdish-dialects.jpg" width="640" alt="Map of the Southern Kurdish dialect groups around Kermanshah and Ilam: SKZ, MAL, KOR, BAD, LAK-K, KOL and BIJ"></p>

<p align="center"><sub><em>Approximate distribution of SK dialect groups (based on Fattah, 2000, and Belelli, 2019)</em>. Ch. 4, Masoud Mohammadirad and Gholamhosein Karimi-Doostan. Figure 4.1 of <em>The Oxford Handbook of Kurdish Linguistics</em> (OUP), reproduced unmodified under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/">CC BY-NC-ND 4.0</a>; see <a href="../assets/maps/README.md">assets/maps</a>.</sub></p>

<p align="center"><img src="../assets/maps/laki-area.png" width="640" alt="Map of the speech zones of Laki, Laki-Kermanshahi, Southern Kurdish and Lori in western Iran"></p>

<p align="center"><sub><em>The speech zones of Laki and neighbouring varieties</em>. Ch. 7, Sara Belelli; © 2023, map construction Salvatore Colella. Figure 7.1 of <em>The Oxford Handbook of Kurdish Linguistics</em> (OUP), reproduced unmodified under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/">CC BY-NC-ND 4.0</a>; see <a href="../assets/maps/README.md">assets/maps</a>.</sub></p>

<p align="center"><img src="../assets/maps/zazaki-area.png" width="640" alt="Map of the area in eastern Turkey where Zazaki is spoken, around Tunceli, Bingöl, Elazığ and Diyarbakır"></p>

<p align="center"><sub><em>Approximate speaker area of Zazakî</em>. Ch. 6, Mahîr Dogan and Ludwig Paul. Figure 6.1 of <em>The Oxford Handbook of Kurdish Linguistics</em> (OUP), reproduced unmodified under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/">CC BY-NC-ND 4.0</a>; see <a href="../assets/maps/README.md">assets/maps</a>.</sub></p>

Gorani-Hawrami in Latin script exists mostly as scholarly transcription; the Handbook prints Gorani only that way (ch. 5, Table 5.1, p. 128). A Latin text in which at least two tokens, or a fifth of all tokens, carry a transcription-only letter (ā ē ī ō ū ǰ ʕ ɛ ħ đ ɣ ə) is returned as `und`, because no practical Kurdish orthography uses those letters. Before this rule, the letter ř made such text score as Latin-script Sorani with confidence 1.0.

Any block in these varieties may still be accepted as `ckb` or `kmr`. For real coverage, use the fastText models of KurdishLID (Ahmadi et al. 2023, MIT licence), which were trained on 2,400 lines for each of the labels `ku`, `ckb`, `sdh`, `hac` and `zza`. The KurdishLexicography word lists are under CC BY-NC-SA 4.0 and cannot be copied into a GPL toolkit. Hassani & Medjedovic (2016) also show that Kurmanji and Sorani can be told apart from short texts.

<!-- nav:bottom -->
---
[← Unicode and shared normalization](04-unicode-normalization.md) · [⌂ Contents](00-index.md) · [Tokenization →](06-tokenization.md)
<!-- nav:bottom -->
