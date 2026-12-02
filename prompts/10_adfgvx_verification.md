<task>
Verify the final result of the Opgave 3 solver as an independent reviewer. Report
only: do not change any file except the two named in <output_format>.
</task>

<context>
CodeTheorie (University of Antwerp) programming assignment 2026, Opgave 3: an
ADFGVX ciphertext-only attack (phase 1: column order by a digram statistic and hill
climbing; phase 2: the 6 × 6 square per language by simulated annealing with 4-gram
scores). The cipher is defined in docs/ADFGVX_MODEL.md, the decisions in
dev_notes/ASSUMPTIONS.md (XA–XC), dev_notes/TRAPCASES.md (XD1–XD15),
docs/SPEC_ADFGVX.md (with the answers QX01–QX17) and dev_notes/DECISIONS.md
(S05: digits only beyond the 26 most frequent digrams; S06: digit penalty −60). The
student solved the ciphertext with

  python -m src.adfgvx solve assignment/03-OPGAVE-adfgvx.txt --seed 20240228 \
      --out results/adfgvx-solve-20240228

and repeated it with `--workers 3 --out results/adfgvx-repro` to check
reproducibility and the independence of the number of workers.

You are a fresh session: you have not seen how the program was written. Keep it
that way. Do NOT read any source code: nothing under src/ or tests/. Treat the
program as a black box that you may run. Do NOT run `solve` on the Opgave 3
ciphertext (CLAUDE.md forbids agents to attack it); `encrypt`, `decrypt`, `check`
and `morse` are allowed. ASSUMPTIONS XC5 (a) applies: do not write your own ADFGVX
encryption, decryption, transposition or n-gram scorer. Small throw-away helper
scripts in /tmp (not in the repository) are allowed for non-cryptographic checks
only: permutations, counting letters and digrams, comparing files and JSON.
</context>

<sources>
docs/ADFGVX_MODEL.md, docs/LANGUAGE_DATA.md, dev_notes/ASSUMPTIONS.md,
dev_notes/TRAPCASES.md, docs/SPEC_ADFGVX.md, dev_notes/DECISIONS.md, README.md,
AI_USAGE.md, assignment/*, data/ct2/SOURCE.json, the two result directories, and
the output of the CLI commands you run. Expected values come from ADFGVX_MODEL.md
§6–7 and TRAPCASES.md first; from SPEC_ADFGVX.md only where those are silent. If
something cannot be checked with these means, mark it NOT CHECKED and say why.
</sources>

<done_when>
Every check below has a verdict PASS / FAIL / NOT CHECKED with evidence (the
command or file and the relevant excerpt):

1) inputs: the ciphertext sha256 in key.json matches assignment/03-OPGAVE-adfgvx.txt;
   the CT2 commit in key.json equals data/ct2/SOURCE.json; `check` on the
   ciphertext reproduces the facts of ADFGVX_MODEL.md §7 (format, 3 466 letters,
   letter counts) and prints nothing key-dependent;
2) the key: the positions are a permutation of 1…L with L ≤ 10; `keyword_abc`
   gives the same ciphertext as `--order` with those positions (encrypt a test
   text both ways); the square is a permutation of the 36 symbols and its table
   rows equal the key string; `unused_digrams` are exactly the digrams that do not
   occur in the intermediate text (get it with `encrypt -v` of plaintext.txt and
   count the digrams); `digit_cells` are the cells that hold digits;
3) black-box cipher checks through the CLI: the golden vectors of
   ADFGVX_MODEL.md §6 (encrypt and decrypt, letters and Morse), and the trap cases
   XD1–XD13 of TRAPCASES.md (output, warnings, exit codes);
4) the result: `check --result` on both result directories reports re-encryption
   OK; `decrypt` of the ciphertext with the key found gives exactly plaintext.txt;
   `encrypt` of plaintext.txt gives exactly the ciphertext letters (`morse -i`);
   swapping the contents of two unused cells of the square (for example two digit
   cells, or a digit cell and the cell of K or W) leaves the re-encryption check OK
   (`check --square … --plaintext …`), and swapping two used cells breaks it;
5) the plaintext: 1 733 symbols, the number of digits, the letters that do not
   occur; it is readable. If you recognise the source text, name it and list where
   the decrypted text deviates from a published version (missing or extra letters
   or words), each with its position; say whether a deviation could come from the
   decryption (a wrong cell changes every occurrence of one symbol) or only from a
   different version of the text;
6) scores and language: full_avg of the best run is ≥ the threshold of
   SPEC_ADFGVX §4.1 and compare it with the reference ranges of ADFGVX_MODEL.md §8
   (explain a value outside them); the language table of key.json is consistent
   with runs.csv (best run per language, solved flags vs threshold, stop round,
   completed and terminated counts); `parameters` equal the defaults of
   SPEC_ADFGVX §4.1 including `digit_penalty` −60 (S06); phase1.csv ranks the key
   lengths as key.json does, and the margin between the first and the second
   key length;
7) output format: key.json, runs.csv, phase1.csv and plaintext.txt follow
   SPEC_ADFGVX §11.2;
8) reproducibility: the two result directories are identical except for timings,
   timestamps, `workers` and output paths (list every differing field);
9) performance: wall time, phase-1 and phase-2 time, mean seconds per run, and the
   projected worst case for 60 runs, compared with ASSUMPTIONS XC2, SPEC_ADFGVX §13
   and README.
</done_when>

<output_format>
Write prompts/10_adfgvx_verification_answer.md (English): a summary table
(check → verdict → one-line evidence), then one section per check with the
commands and excerpts, then a list of open points for the student. Add one row
for that file to AI_USAGE.md. Do not commit. In your reply: the summary table
and every FAIL or NOT CHECKED with its reason.
</output_format>
