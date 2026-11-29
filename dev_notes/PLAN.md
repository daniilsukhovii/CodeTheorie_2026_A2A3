# PLAN.md — CodeTheorie programming assignment, Opgave 2 (Playfair) first

***
This is an internal plan, not a specification.
This plan cannot be used to record decisions, derive assumptions, or record expected behavior.
This plan contains only an initial line of direction for the programmer only, which he can freely interpret, create, and make variations on as he builds the system.
***

Written 16 November 2026. Deadline of the assignment: **Tuesday 1 December 2026**.
A short meeting with the teacher is planned "after ±4 weeks" (date to be agreed);
an oral discussion follows after the deadline.

## 1. Goal

1. Solve Opgave 2: recover the 5 × 5 key square from the ciphertext alone, identify
   the language and decrypt the full text.
2. Build the parts every Opgave needs (text normalisation, six-language statistics,
   scoring interface, a generic annealing search, CLI and result conventions,
   fixtures, benchmark) as a shared package, so that a group — if one is formed —
   can build Opgaven 1, 3 and 4 on it.
3. Have a demonstrable, honest piece of own work for the meeting with the teacher,
   even though no de facto group exists, with the smallest amount of own coding
   time: **≈ 4–6 hours of kernel work** (§5).

Why Opgave 2: one standard attack (simulated annealing on the square, guided by a
language score), a planning prototype solved every matched-language synthetic case
in ≈ 2 minutes (PLAYFAIR_MODEL.md §8), and the search loop plus the scorer are
exactly what Opgaven 1 and 3 need later.

Deliverables required by `assignment/instructions.txt`: a runnable, sufficiently
commented program with a README per Opgave, and a report of at most 2 pages per
Opgave with references that states where AI was used to generate code.

## 2. Working method (same as the AI practicum project)

```
ASSUMPTIONS.md (student) ─► prompt 01 ─► SPEC.md (agent) ─► student review, answers open questions
        ─► prompt 02 ─► infrastructure + kernel stubs + tests (agent)
        ─► student implements kernels (no AI code) ─► tests green
        ─► prompt 03 verification (fresh session) ─► prompt 04 audit (fresh session)
        ─► prompt 05 fixes (agent: infrastructure only; student: kernels) ─► report
```

- The **student** decides (ASSUMPTIONS.md, DECISIONS.md) and writes all
  cryptanalysis code. The **agent** (Claude Code) writes infrastructure, stubs
  with pseudocode and hints, tests and documentation. Verification and audit run
  in **fresh sessions** without the conversation history, so they cannot inherit
  interpretations.
- What AI shortens is only the path from information on the internet to the
  place where code is written: pseudocode and hints in the stubs replace searching.
  No kernel code comes from AI. `AI_USAGE.md` records every generated file.

## 3. Repository

Suggested name: `CodeTheorie_26_27_Programmeeropdracht` (one repository for all four
Opgaven; Opgave 2 first).

Files prepared now (this package):

| File | Role | Who |
|---|---|---|
| `PLAN.md` | this plan | AI, approved by student |
| `CLAUDE.md` | rules for every agent session, incl. the kernel boundary | AI, approved by student |
| `ASSUMPTIONS_TEMPLATE.md` → `ASSUMPTIONS.md` | the student's decisions and trap-case expectations | **student** |
| `docs/PLAYFAIR_MODEL.md` | exact cipher definition, golden vectors, data facts, feasibility numbers | AI from the course notes and slides, verified |
| `docs/LANGUAGE_DATA.md` | source, licence and format of the six-language statistics | AI, verified |
| `prompts/01_spec.md` | first substantive prompt → SPEC.md | AI, approved by student |
| `prompts/02_infrastructure.md` | second prompt → infrastructure, stubs, tests | AI, approved by student |

`assignment/` already contains `instructions.txt` and `02-OPGAVE-playfair.txt`
(copied unchanged from the course archive). The course notes and slides are not
committed (size, copyright); PLAYFAIR_MODEL.md cites their pages and slides.

## 4. Who writes what

| Component | Owner | Reused by Opgave |
|---|---|---|
| Text normalisation (A–Z, upper case) | agent | 1 2 3 4 |
| CT2 language data: fetch script, loader, A–Z projection, renormalisation, optional J folding | agent | 1 2 3 4 |
| Fixtures (six languages) + SOURCES.md | agent | 1 2 3 4 |
| **n-gram score function, language choice** | **student** | 1 2 3 4 |
| **Generic annealing loop** (initial key, mutate, score, schedule → best key) | **student** | 1 2 3 (substitution stage of ADFGVX, transposition keys) |
| **Key square** (keyword construction, letter → position) | **student** | 2 (3 uses a 6 × 6 square) |
| **Plaintext preparation** (J → I, X insertion, padding) | **student** | 2 |
| **Digraph encryption / decryption** (three rules) | **student** | 2 |
| **Key mutations** (letter, row, column swaps) | **student** | 2 (pattern reused in 3) |
| **Plaintext clean-up** (optional: X, I/J) | **student** | 2 |
| Ciphertext validation and statistics | agent | 2 |
| CLI, result files, logging, progress, timing | agent | conventions: all |
| Orchestration (languages × restarts × seeds, parallel processes) | agent | 1 2 3 |
| Benchmark harness | agent | 1 2 3 4 |
| Verification (prompt 03), audit (prompt 04) | agent, fresh sessions | — |
| Report, README review, oral defence | **student** | — |

Not covered by Opgave 2 but shared by 1 and 3: **columnar transposition** — a
natural first task for a group member.

## 5. Phases and schedule

Hours are estimates of the student's own time. The **kernel hours** (rows K1–K6) are
the coding work; the other rows are reading, deciding and reviewing.

| # | When | Step | Output | Student h |
|---|---|---|---|---|
| P0 | Mon 16 Nov | Create repo, copy files, fill ASSUMPTIONS.md from the template (incl. the expected behaviour of the trap cases) | ASSUMPTIONS.md | 1–1.5 |
| P1 | Mon 16 – Tue 17 Nov | Run **prompt 01**; review SPEC.md (checklist §6); answer its open questions | SPEC.md | 1 |
| P2 | Tue 17 Nov | Run **prompt 02**; check `pytest -m "not kernel"` green, stubs intact, README works | infrastructure | 0.5 |
| K1 | Tue 17 Nov | Key square: keyword construction, positions | PALMERSTON square | 0.5 |
| K2 | Tue 17 – Wed 18 Nov | Plaintext preparation, digraph encryption and decryption | three golden vectors green | 1–1.5 |
| K3 | Wed 18 Nov | Score function + language choice | fixtures identified | 1 |
| K4 | Thu 19 Nov | Key mutations | property tests green | 0.5 |
| K5 | Thu 19 Nov | Annealing loop + schedule | synthetic messages solved | 1–2 |
| — | **meeting-ready** | demo §7 | | |
| K6 | Fri 20 Nov | Optional clean-up; full solve of Opgave 2 | plaintext, key | 0–0.5 |
| P3 | Sat 21 Nov | **Prompt 03** verification (fresh session) | verification report | 0.5 |
| P4 | Sun 22 – Mon 23 Nov | **Prompt 04** audit (fresh session) → **prompt 05** fixes | audit + fixes | 1 |
| P5 | Tue 24 – Thu 26 Nov | Report (≤ 2 pages), final README | report | 2 |
| — | Fri 27 Nov – Tue 1 Dec | Buffer; submit | | |

- Kernel work K1–K6: **≈ 4–6 hours** (K6 optional).
- All student work including decisions, reviews and report: ≈ 10–12.5 hours.
- Finishing early leaves the last week free for a second Opgave if a group is formed
  or the teacher expects more.

Kernel order follows dependencies: K1 → K2 → K3 → K4 → K5 → K6.

## 6. Review checklists

**SPEC.md (after prompt 01)** — I check myself:
- the three golden vectors, the single-digraph examples and the PALMERSTON square are
  copied correctly;
- the rectangle rule order: first the corner in the row of the **first** letter;
- decryption: left / up / rectangle unchanged;
- my choices for `XX`, odd length, validation, language strategy and schedule appear
  exactly as I wrote them; nothing extra decided;
- the score units (log base, sum or average, letters scored) and the temperature
  schedule are consistent with each other;
- every kernel of §4 listed as a student kernel, nothing of mine assigned to the agent;
- the CT2 format and the A–Z projection match LANGUAGE_DATA.md.

**Infrastructure (after prompt 02):**
- `grep -rn "STUDENT KERNEL"` lists exactly the kernels of §4; every body is the
  NotImplementedError line; docstrings contain pseudocode, not Python;
- no test contains a working Playfair, scorer or annealing loop;
- fetch script works from a clean clone; README steps work verbatim.

## 7. What to show at the meeting

Short and honest; everything shown runs from a clean clone.

1. The plan, the division of work and AI_USAGE.md (how AI is used and where not).
2. `docs/PLAYFAIR_MODEL.md`: the rules taken from the notes and slides, the golden
   vectors, the open questions — and the questions themselves (§8).
3. Live: my Playfair reproduces the three course examples; decrypt ∘ encrypt = identity.
4. Live: language identification of the six fixture texts — the shared scorer the
   whole group can use.
5. Live: a synthetic message (random square) solved in about two minutes, with the
   score rising while the temperature falls.
6. Status: the real Opgave 2 solution (key, language, first sentence) or its expected date.

## 8. Questions for the teacher

1. Group: the tentative group assignment was never completed (other students were
   absent); how should I continue — alone with a reduced scope, or in a new group?
2. The four cipher questions of PLAYFAIR_MODEL.md §9 (exact variant; doubled X and odd
   length; language of the plaintext; form in which the plaintext should be reported).
3. May shared code (language statistics, scorer, annealing loop) be used across Opgaven
   and across group members, and how should authorship be indicated?

## 9. Later prompts (outlines; full text written when the step is reached)

| File | Session | Purpose | Key constraints |
|---|---|---|---|
| `prompts/03_verification.md` | fresh, no history | Verify the final result: the square is a permutation of the 25 letters; re-encrypting the prepared plaintext with it gives the ciphertext exactly; the average score is in the real-text range; the result is invariant under the 25 equivalent shifts; the run is reproducible from its seed. If ASSUMPTIONS C5 allows: independent reference Playfair used only here, labelled AI-generated. | must not read `src/` kernels; reports, does not fix |
| `prompts/04_audit.md` | fresh, no history | Review the whole repository against SPEC.md and PLAYFAIR_MODEL.md: bugs, convention mismatches, untested paths, misleading docs; numbered findings AUD-n with severity | reports only, no edits |
| `prompts/05_audit_fixes.md` | normal | Fix the accepted AUD findings in infrastructure; list kernel findings for the student | must not touch student kernels |
| `prompts/06_report_review.md` (optional) | fresh | Check the report draft against the 2-page limit, the AI-usage requirement and the references | comments only; the student writes the text |

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The teacher used another Playfair variant | three golden vectors from the notes and slides; question 2 of §8; ASSUMPTIONS A1 (b) as fallback |
| The search freezes in a wrong square | tested schedule as reference point (PLAYFAIR_MODEL.md §8); restarts; row/column swaps; synthetic tests in all six languages before the real run |
| Wrong language table | prototype: unrelated table fails (17–19 % letters) → one search per language (ASSUMPTIONS A5) |
| Runtime | ≈ 2 min per run in the prototype; prefix scoring; parallel processes; benchmark in the repo |
| Plaintext with inserted X and I for J looks "wrong" | report the prepared plaintext; optional, labelled heuristic clean-up; PLAYFAIR_MODEL.md §9 question 4 |
| Agent implements a kernel "helpfully" | CLAUDE.md rule; test that stub bodies are unchanged until the student replaces them; review checklist §6 |
| Time: four Opgaven, no group, 15 days | Opgave 2 fits in ≈ 4–6 kernel hours; raise the group question before the meeting, by e-mail if the meeting date is late |

## 11. Report outline for Opgave 2 (≤ 2 pages)

1. Cipher model and conventions (PLAYFAIR_MODEL.md, with the open points).
2. Attack: language score, mutations, annealing schedule, restarts, language choice.
3. Result: key square (and keyword, if recognised), language, first sentence; runtime;
   how X and I/J are presented.
4. Validation: golden vectors, re-encryption check, synthetic end-to-end tests, audit
   findings.
5. AI usage: what was generated (AI_USAGE.md), what was written by hand (all kernels),
   the prompts (appendix or repository).
6. References: course notes ch. 1 and slides of lesson 1; CrypTool 2 LanguageStatistics;
   Gutenberg fixtures; tools used.
