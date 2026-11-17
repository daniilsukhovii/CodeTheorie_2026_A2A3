<task>
Verify the final result of the Opgave 2 solver as an independent reviewer. Report
only: do not change any file except the two named in <output_format>.
</task>

<context>
CodeTheorie (University of Antwerp) programming assignment 2026, Opgave 2: a
Playfair ciphertext-only attack (simulated annealing with 4-gram language
scores). The cipher is defined in docs/PLAYFAIR_MODEL.md, the decisions in
ASSUMPTIONS.md, SPEC.md (with the answers of §15 and the changes tagged
"(change 02b)") and DECISIONS.md (S01–S04). The student solved the ciphertext
with

  python -m codetheorie.playfair solve assignment/02-OPGAVE-playfair.txt --seed 20240228 --filler Q

and repeated the same command with `--out results/repro` to check
reproducibility. The two result directories are
results/playfair-20261117-211140/ and results/repro/.

You are a fresh session: you have not seen how the program was written. Keep it
that way. Do NOT read any source code: nothing under codetheorie/, tests/,
benchmarks/ or scripts/. Treat the program as a black box that you may run.
Do NOT run `solve` (CLAUDE.md forbids agents to attack the real ciphertext);
`encrypt`, `decrypt` and `check` are allowed. ASSUMPTIONS C5 (a) applies: do not
write your own Playfair encryption or decryption and no n-gram scorer. Small
throw-away helper scripts in /tmp (not in the repository) are allowed for
non-cryptographic checks only: permutations, the 25 cyclic shifts of a square,
counting letters, comparing files and JSON.
</context>

<sources>
docs/PLAYFAIR_MODEL.md, docs/LANGUAGE_DATA.md, ASSUMPTIONS.md, SPEC.md,
DECISIONS.md, README.md, AI_USAGE.md, assignment/*, data/ct2/SOURCE.json, the
two result directories, and the output of the CLI commands you run. Expected
values come from PLAYFAIR_MODEL.md §6–7 and ASSUMPTIONS.md D first; from SPEC.md
only where those are silent (the filler-Q cases of change 02b). If something
cannot be checked with these means, mark it NOT CHECKED and say why.
</sources>

<done_when>
Every check below has a verdict PASS / FAIL / NOT CHECKED with evidence (the
command or file and the relevant excerpt):

1) inputs: the ciphertext sha256 in key.json matches assignment/02-OPGAVE-playfair.txt;
   the CT2 commit in key.json equals data/ct2/SOURCE.json; `check` on the
   ciphertext reproduces the facts of PLAYFAIR_MODEL.md §7;
2) the key: key_found, key_canonical and keyword.shifted_key are permutations of
   the 25 letters without J; key_canonical has A at row 0, column 0; all three
   belong to the same class of 25 cyclic shifts (SPEC §5.6–5.7); the "square"
   rows equal key_canonical;
3) the keyword: shifted_key = keyword + tail, and tail is exactly the unused
   letters in alphabetical order; check the claim that the keyword equals
   HERBERTGEORGEWELLS + TIMEMACHINE with repeated letters removed (J → I);
4) black-box cipher checks through the CLI with the course square (keyword
   PALMERSTON): the three golden vectors and the single-digraph examples of
   PLAYFAIR_MODEL.md §6 (encrypt and decrypt), the trap cases D1–D13 of
   ASSUMPTIONS.md (output, warnings, exit codes), and the filler-Q cases of
   SPEC §11.2 / §11.11 (change 02b);
5) the result: `check --result` on both result directories reports
   re-encryption OK; `decrypt` of the ciphertext with key_found, with
   key_canonical and with keyword.shifted_key gives exactly plaintext.txt;
   `decrypt --clean --filler Q` gives exactly line 2 of plaintext_clean.txt;
6) the plaintext: length 3 404 prepared and 3 350 clean; the removed letters are
   exactly the Q's between two equal letters of consecutive pairs plus one final Q
   (DECISIONS S02: 53 + 1); every remaining Q and X is part of a real word; the
   clean text is readable. If you recognise the source text, name it and list
   where the decrypted text deviates from the published text (missing or extra
   letters or words), each with its position;
7) scores and language: full_avg of the best run is above the threshold of
   SPEC §7.5 and inside the real-text range of LANGUAGE_DATA.md §1.3; the
   language table of key.json is consistent with runs.csv (best run per
   language, solved flags vs threshold, stop round, completed and terminated
   counts, equivalent_to_best); explain why another language can reach the same
   canonical key with a lower score;
8) output format: key.json, runs.csv, plaintext.txt and plaintext_clean.txt
   follow SPEC §10.2 including `parameters.filler` and the clean-up header;
9) reproducibility: the two result directories are identical except for
   timings, timestamps and output paths (list every differing field);
10) performance: wall time, mean seconds per run and the worst case for
    max_runs = 60 at 12 workers, compared with ASSUMPTIONS C2, SPEC §12.3 and
    README.
</done_when>

<output_format>
Write prompts/03_verification_answer.md (English): a summary table
(check → verdict → one-line evidence), then one section per check with the
commands and excerpts, then a list of open points for the student. Add one row
for that file to AI_USAGE.md. Do not commit. In your reply: the summary table
and every FAIL or NOT CHECKED with its reason.
</output_format>
