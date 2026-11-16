# LANGUAGE_DATA.md — Where the language statistics come from

Status: **fixed input document**. The assignment ([A] `instructions.txt`) says the
plaintexts are in one of six languages: Dutch, English, German, French, Spanish,
Italian. All four Opgaven need a way to tell "real text in one of these languages"
from garbage, so the language data and the loader are shared infrastructure.

Everything marked **(verified)** was checked during planning (download, decode,
small experiments) with throw-away scripts that are not part of the repository.

---

## 1. Primary source: CrypTool 2 language statistics

| Item | Value |
|---|---|
| Project | CrypTool 2 (open-source e-learning program for cryptography) |
| Repository | <https://github.com/CrypToolProject/CrypTool-2>, folder `LanguageStatistics/` |
| Licence | repository licence file: Apache License 2.0 **(verified)** |
| Companion library (docs) | <https://github.com/CrypToolProject/LanguageStatisticsLibPy> (Apache-2.0) |
| Files used | `{nl,en,de,fr,es,it}-{1,2,3,4,5}gram-nocs.gz` **(verified present)** |
| Meaning of the name | `nocs` = case-insensitive; files with `-sp` include the space symbol (not used: our texts have no spaces) |
| Size of the 4-gram files | 0.3–0.9 MB each (gzip) |

Reachability: the repository is on GitHub, so a coding agent in a sandbox can
fetch it with a sparse, blob-less clone **(verified)**:

```
git clone --depth 1 --filter=blob:none --sparse https://github.com/CrypToolProject/CrypTool-2.git
git sparse-checkout set LanguageStatistics
```

The data files are **not** committed to our repository; a fetch script downloads
them into `data/` (git-ignored) and the README says how to run it.

### 1.1 File format **(verified by decoding)**

After gzip decompression the bytes are written in .NET `BinaryWriter` style:

| Field | Encoding | Example (`nl-1gram`) |
|---|---|---|
| magic | 4 ASCII bytes | `CTLS` |
| language code | string: 7-bit-encoded length prefix + UTF-8 | `02 'n' 'l'` |
| n (gram size) | int32, little-endian | `01 00 00 00` |
| alphabet | string: length prefix (in **bytes**) + UTF-8 | `1A` + `ABC…Z` |
| table | `len(alphabet)^n` × float32, little-endian | dense, row-major |

- Index of the n-gram `c₁c₂…cₙ` is `((a₁·L + a₂)·L + …)·L + aₙ`, where `aⱼ` is the
  position of `cⱼ` in the file's alphabet and `L = len(alphabet)` (in characters).
- Values are **natural-log probabilities**: Σ exp(value) ≈ 1.000 (1-grams exactly 1.0000;
  4-grams 1.000–1.003, the excess being the floor value of unseen n-grams).
- Unseen n-grams have a floor value (4-gram minimum between −18.5 and −23.2).
- Size check: `nl-4gram-nocs` decompresses to 1 827 942 bytes = 38-byte header + 26⁴·4.

### 1.2 Alphabets **(verified)**

| Language | Alphabet in file | L |
|---|---|---|
| nl, en, fr, it | `A–Z` | 26 |
| de | `A–Z` + `ÄÖÜß` | 30 |
| es | `A–Z` + `Ñ` | 27 |

The ciphertexts only use `A–Z`, so for every language the loader must **project**
the table onto `A–Z` (take the sub-array of the 26 letters) and **renormalise**:
`log p'(g) = log p(g) − log Σ_{g' ∈ A–Z^n} p(g')`. Measured A–Z mass of the 4-gram
tables: de 0.973, es 0.999, others ≈ 1.000. Renormalising matters only for
comparing scores *between* languages.

Unknown: how the assignment authors wrote ä/ö/ü/ß/ñ/é in the plaintext (dropped
accent? `AE`? removed?). This is an assumption the student must state
(ASSUMPTIONS.md); its effect on 4-gram scores is small.

### 1.3 Planning experiment **(verified)**

4-gram scores with the projected, renormalised CT2 tables; average log-probability
per 4-gram; test excerpts from §2 (600 random excerpts per length):

| Excerpt length (letters) | 50 | 100 | 200 |
|---|---|---|---|
| Correct language among the 6 | 99.0 % | 99.2 % | 99.7 % |

| Language | real text (200 letters) | uniformly random letters |
|---|---|---|
| nl | −9.28 | −17.46 |
| en | −9.30 | −19.26 |
| de | −8.72 | −18.08 |
| fr | −9.50 | −17.48 |
| es | −10.48 | −17.72 |
| it | −9.71 | −18.78 |

The gap of ≈ 8 nats per 4-gram between language and noise means a wrong key
(≈ random output) is trivially separated from the right one. Partly correct Playfair
squares score in between; that gradient is what the annealing search climbs
(PLAYFAIR_MODEL.md §8).

### 1.4 Playfair-specific remarks

A decrypted Playfair text differs from normal text in two ways (PLAYFAIR_MODEL.md §1, §3):

- it contains **no J** (every J became I), which matters most for Dutch (`IJ` is
  common) and less for the other languages;
- it contains **inserted X's** (between equal letters in a pair, and possibly one at
  the end).

Measured on 200 000 letters of the fixture sources (§2) **(verified)**:

| | nl | en | de | fr | es | it |
|---|---|---|---|---|---|---|
| J per 1 000 letters (become I) | 19.1 | 1.3 | 2.6 | 6.1 | 5.1 | 0.1 |
| inserted X per 1 000 letters | 36.9 | 17.9 | 15.7 | 17.7 | 10.4 | 23.4 |

Dutch is affected most: after J → I, the frequent `IJ` becomes the doubled pair `II`
whenever it falls into one digraph, which then gets an X.

Whether the tables are adapted to this (for example by folding J into I, giving a
25-letter table) is a student decision (ASSUMPTIONS A6). The planning prototype used
the unadapted 26-letter tables and still solved all correctly-matched synthetic cases.

## 2. Test texts (fixtures)

Short public-domain excerpts per language, used only by the tests (language
identification, synthetic Playfair messages). Each fixture file records its source.

| Language | Source | Notes |
|---|---|---|
| nl, de, fr, es, it | <https://github.com/NadaAldarrab/s2s-decipherment>, `gutenberg-data.zip`, files `<language>.test` | Project Gutenberg books; lower case, letters separated by spaces, `_` = word boundary, accents already removed (pure ASCII) **(verified)**. The repository has no licence file; the texts are Project Gutenberg public-domain books. Use excerpts of a few thousand letters only. Paper: Aldarrab & May, arXiv:2012.15229. |
| en | NLTK data, Gutenberg corpus: <https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/gutenberg.zip>, e.g. `austen-emma.txt` | Project Gutenberg, public domain; reachable from the sandbox **(verified)** |

Fixtures must be **different texts** from whatever the scoring tables were built
on (CT2 does not document its corpora, so this cannot be guaranteed; note it in
the report as a limitation).

## 3. Alternatives considered

| Source | Why not primary |
|---|---|
| Leipzig Corpora Collection (sentence corpora for all six languages) | download is outside GitHub (not reachable for the agent) and under the Leipzig terms of use; would require building our own tables — possible later, if CT2 turns out to be insufficient |
| K. Pommerening, Univ. Mainz (bigram tables) | only English, German, French; bigrams only |
| Building tables from the Gutenberg fixtures | possible fallback, but then the test texts would no longer be independent of the tables |
| CT2 dictionaries `Dictionary_<lang>.dic` | gzip with an undocumented tree format (`CT2DIC` header, ≈ 100 000 words for nl); not needed for n-gram scoring — out of scope |

## 4. Citation for the report

- CrypTool 2 Project, *LanguageStatistics* (n-gram files), Apache-2.0,
  https://github.com/CrypToolProject/CrypTool-2 (accessed on the date of download;
  record the commit hash printed by the fetch script).
- N. Aldarrab, J. May, *Can Sequence-to-Sequence Models Crack Substitution Ciphers?*,
  arXiv:2012.15229 — Project Gutenberg test data.
- NLTK Data, Gutenberg corpus.
