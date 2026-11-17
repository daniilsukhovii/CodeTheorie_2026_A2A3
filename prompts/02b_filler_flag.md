<task>
Add a `--filler LETTER` option: the letter that Playfair inserts between two equal
letters of a pair and as padding at an odd end. Update SPEC.md, the infrastructure,
the stubs' signatures and docstrings of K03 and K20, and the tests. Do not change
the bodies of any student kernel.
</task>

<context>
DECISIONS.md S01–S03 (2026-11-17): the teacher's answer T1 ("X as separator and
as padding") was recorded from memory; the first solve of Opgave 2 shows Q as the
filler (53 times between equal letters of a pair, once as final padding), so
plaintext_clean.txt still contains every Q. Decision S03: the filler becomes a
parameter, default X (course model, ASSUMPTIONS A2). With filler F, the
alternative filler (used when F would create FF, the generalisation of A2) is Q
if F = X, otherwise X. The search does not depend on the filler.

K03 (`prepare_plaintext`) and K20 (`clean_plaintext`) are already implemented by
me. You may change their signature line and docstring (stub territory), never
their bodies; I will update the bodies myself afterwards. With F = X the new rules
give exactly the old results, so all existing tests must stay as they are.
</context>

<sources>
DECISIONS.md (S01–S03), SPEC.md, ASSUMPTIONS.md, CLAUDE.md,
docs/PLAYFAIR_MODEL.md, the current code and tests. If something is ambiguous,
stop and ask; do not decide.
</sources>

<done_when>
1) SPEC.md updated, each changed place tagged "(change 02b)":
   - §15.1 T1: note that the answer was recorded from memory and that the data
     show Q (DECISIONS S01–S02);
   - §4.2 / §5.3: `prepare_plaintext(letters: str, filler: str = "X") -> str`;
     step 3 reads: filler F; if a = F the alternative filler is used (Q if F = X,
     else X), for doubled letters and for padding;
   - §5.10: `clean_plaintext(prepared: str, filler: str = "X") -> str`; rules 1
     and 2 use F instead of X; the alternative filler is never removed (Q08
     unchanged in meaning);
   - §7.5: constant `FILLER = "X"` and flag `--filler`; §10.1: `--filler` for
     `encrypt`, `decrypt` (used by `--clean`) and `solve`; §10.2.1: `filler` in
     `parameters` of key.json; §10.2.3 / §10.2.5: the clean-up header and the
     summary name the filler letter;
   - §11.2 / §11.11: the new test cases of point 4;
2) validation: `--filler` accepts one letter of PLAYFAIR25, case-insensitive
   (`q` → `Q`); `J` or anything else → exit 2 with
   `Error: --filler must be one letter A-Z except J`;
3) code: `config.FILLER`; the CLI passes the filler to K03 (encrypt) and K20
   (decrypt --clean, solve); `SolveConfig`, key.json, plaintext_clean.txt header
   and summary carry it; `PlayfairKernels` types, `tests/fakes.py` and the
   preflight (SPEC §8.7) accept the new parameter; the re-encryption check and
   `check` stay unchanged (they use the prepared text);
4) new kernel tests (marker `kernel`, docstring cites "SPEC §5.3/§5.10 (change
   02b)"), all with the course square PALMERSTON where a ciphertext is given:
   - `prepare_plaintext("BALLOON", "Q") == "BALQLOON"`, encrypt → `CPMKMTNR`;
   - `prepare_plaintext("TAQQI", "Q") == "TAQXQI"`, encrypt → `SLKYUK`;
   - `prepare_plaintext("BOQ", "Q") == "BOQX"`, encrypt → `FRKY`;
   - `prepare_plaintext("CAT", "Q") == "CATQ"`, encrypt → `ISOK`;
   - `prepare_plaintext("LORDGRANVILLESDINNERPARTY", "Q") ==
     "LORDGRANVILQLESDINNERPARTY"`, encrypt → `MTTBBNESWHMKMPTCUSGNBRPSOX`;
   - `clean_plaintext("BALQLOON", "Q") == "BALLOON"`;
     `clean_plaintext("CATQ", "Q") == "CAT"`;
     `clean_plaintext("TAQXQI", "Q") == "TAQXQI"` (alternative filler kept);
     `clean_plaintext("LORDGRANVILQLESDINNERPARTY", "Q") ==
     "LORDGRANVILLESDINNERPARTY"`;
   - property, for F in {X, Q} and 500 seeded random strings: the invariants of
     §5.3 with F; `clean_plaintext(prepare_plaintext(s, F), F) == s` (J → I)
     whenever s contains neither F nor the alternative filler;
   - existing tests unchanged; calls without the argument still mean F = X;
5) infrastructure tests (not `kernel`): flag validation and exit code; the filler
   reaches key.json, the clean-up header and the summary (with fake kernels);
6) README: the option, and the command for Opgave 2:
   `python -m codetheorie.playfair solve assignment/02-OPGAVE-playfair.txt --filler Q`;
7) docstrings of K03 and K20: contract, pseudocode, examples and hints rewritten
   with F (including the alternative filler and the Q examples above), plus a
   short "What changed (02b)" note telling me which literals in my body to replace;
8) `pytest -m "not kernel"` passes; `pytest -m kernel` passes except the new
   filler tests, which fail only because my bodies still ignore `filler`; ruff
   passes; AI_USAGE.md lists the changed files under this prompt; all text in
   English.
</done_when>

<output_format>
Write the files; do not commit. In your reply: (1) the SPEC.md edits
(section → old → new), (2) every point where you had to interpret, (3) exactly
which lines of my K03 and K20 bodies I must change, (4) the test command outputs.
</output_format>
