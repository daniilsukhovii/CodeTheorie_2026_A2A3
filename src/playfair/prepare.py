"""Plaintext preparation and heuristic clean-up — student kernels K03, K20 (SPEC.md §4.2)."""


# STUDENT KERNEL
def prepare_plaintext(letters: str, filler: str = "X") -> str:
    """K03 — prepare a plaintext for Playfair encryption: J → I, fillers, padding.

    Contract
        letters : string over A-Z (J allowed), already normalised by the CLI (SPEC §9.1:
                  whitespace removed, upper case, no other characters). May be empty.
        filler  : the filler letter F, one letter of PLAYFAIR25 (A-Z without J), upper case;
                  already validated by the CLI (`--filler`, SPEC §10.1). Default "X" = the
                  course model [M §3, S A2]; Opgave 2 uses "Q" (DECISIONS S02, S03).
        returns : the prepared text, read as consecutive digraphs (pairs) 0-1, 2-3, …
    Rules [M §3, S A2, DECISIONS S03] (SPEC §5.3, change 02b)
        1. Replace every J by I (FIRST, before forming pairs).
        2. Read left to right. Let a be the next unread letter.
           - no letter follows a      → emit (a, P) and stop       (padding)
           - b = next letter, b ≠ a   → emit (a, b), advance by 2
           - b = a                    → emit (a, P), advance by 1   (b starts the NEXT pair)
        3. The inserted letter P is the filler F — except when a = F, then P is the
           ALTERNATIVE filler G, where G = Q if F = X, and G = X for every other F
           (generalisation of [S A2]). This holds both for a doubled letter (FF → FG,
           continue at the second F) and for padding (…F at an odd end → FG).
           With F = X this is exactly the course rule: XX → XQ, …X → XQ.
    Examples with F = X (the default; calls without `filler` mean F = X)
        LORDGRANVILLESDINNERPARTY → LORDGRANVILXLESDINNERPARTY
                                    (LO RD GR AN VI LX LE SD IN NE RP AR TY)
        WISKUNDEISLEUK            → WISKUNDEISLEUK
        AARDRIJKSKUNDEOOK         → AXARDRIXIKSKUNDEOXOK         (I J counts as a doubled letter!)
        BALLOON → BALXLOON    TAXXI → TAXQXI    BOX → BOXQ    JIJ → IXIXIX    "" → ""
    Examples with F = Q (alternative filler G = X)
        LORDGRANVILLESDINNERPARTY → LORDGRANVILQLESDINNERPARTY   (… VI LQ LE …)
        BALLOON → BALQLOON    TAQQI → TAQXQI    BOQ → BOQX    CAT → CATQ
        (encrypted with the PALMERSTON square: CPMKMTNR, SLKYUK, FRKY, ISOK,
         MTTBBNESWHMKMPTCUSGNBRPSOX)
    Invariants
        - even length; no J; no pair (a, a);
        - every inserted letter is F, or G directly after an F;
        - deleting the inserted fillers gives back the input with J → I;
        - only equal letters INSIDE ONE PAIR are separated: in …DINNER… the split is
          SD IN NE, so no filler goes between the two N [M §3].

    Pseudocode
        IF filler = 'X' THEN alternative ← 'Q' ELSE alternative ← 'X' END
        s ← letters with every 'J' replaced by 'I'
        out ← empty list ; i ← 0
        WHILE i < length(s) DO
            a ← s[i]
            IF a = filler THEN p ← alternative ELSE p ← filler END
            IF i + 1 = length(s) THEN                     ⟵ a is the last letter
                append a, p to out ; i ← i + 1
            ELSE IF s[i + 1] = a THEN                     ⟵ doubled letter inside the pair
                append a, p to out ; i ← i + 1            ⟵ advance by ONE
            ELSE
                append a, s[i + 1] to out ; i ← i + 2
            END
        END
        RETURN out joined into one string
    Hints
        - Think in PAIRS, not in letters: the doubled-letter check compares the two letters
          that would form the current pair, not every neighbouring pair of letters.
          "Insert a filler between every double letter" is wrong (it would change DINNER).
        - After a filler, advance by ONE letter: the second of the two equal letters starts
          the next pair (BALLOON: BA, LX, LO, ON; with F = Q: BA, LQ, LO, ON).
        - The choice between F and G depends on a (the first letter of the pair), so with
          F = Q the input QQ gives QX, and a Q left alone at the end gives QX too.
        - Do not let a local variable overwrite the parameter `filler`: the letter actually
          inserted (p above) changes per pair, F does not.
        - Build a list and join once; string concatenation in a loop is quadratic.

    What changed (02b)
        New parameter `filler` (default "X"). In the current body, the line that sets the
        inserted letter uses the literals 'Q' (when a is 'X') and 'X' (otherwise): replace
        the comparison literal 'X' by F, the 'Q' by the alternative filler G (Q if F = X,
        else X; compute it once before the loop) and the other 'X' by F. That line assigns
        to the name `filler`, which now shadows the parameter: give the inserted letter
        another name and use that name in the two `out.append(...)` calls of the padding
        and doubled-letter branches. With F = X the results are unchanged.

    Complexity: O(len(letters)).
    References: SPEC.md §4.2, §5.3 (change 02b), §11.2, §11.11 (D1-D4, D6);
    docs/PLAYFAIR_MODEL.md §3, §6; course notes [N] ch. 1, Example 1.3, pp. 19-21 ("dubbele
    letters wel scheiden"); slides [L] les 1, slide 18 ("Bij oneven aantal letters: extra X
    achteraan"); ASSUMPTIONS.md A2, D1-D4, D6; DECISIONS.md S01-S03.
    """

    alternative = 'X'
    if filler == 'X':
        alternative = 'Q'

    s = letters.replace("J", "I")
    out = []
    i = 0
    while i < len(s):
        a = s[i]
        inserted = alternative if a == filler else filler
        out.append(a)

        if i + 1 == len(s):
            out.append(inserted)
            i += 1
        elif s[i + 1] == a:
            out.append(inserted)
            i += 1
        else:
            out.append(s[i + 1])
            i += 2

    return ''.join(out)




# STUDENT KERNEL
def clean_plaintext(prepared: str, filler: str = "X") -> str:
    """K20 — HEURISTIC clean-up of a prepared/decrypted plaintext [S B5].

    Contract
        prepared : A-Z text of even length (a decryption, read as digraphs 0-1, 2-3, …).
        filler   : the filler letter F, one letter of PLAYFAIR25, upper case; already
                   validated by the CLI (`--filler`). Default "X" (course model); Opgave 2
                   uses "Q" (DECISIONS S02, S03).
        returns  : a (possibly) shorter string with these F's removed
                   (SPEC §5.10, change 02b):
                   1. for every digraph i that is (a, F) and whose next digraph i + 1
                      starts with the same letter a, remove that F;
                   2. if the text then ends in F, remove that final F.
                   No other change: I is NOT turned back into J, and the ALTERNATIVE
                   filler G of K03 (Q if F = X, else X) is NEVER removed (answer Q08).
    Examples with F = X (the default; calls without `filler` mean F = X)
        LORDGRANVILXLESDINNERPARTY → LORDGRANVILLESDINNERPARTY
        AXARDRIXIKSKUNDEOXOK       → AARDRIIKSKUNDEOOK
        BALXLOON → BALLOON    CATX → CAT    TAXQXI → TAXQXI (unchanged)
    Examples with F = Q
        LORDGRANVILQLESDINNERPARTY → LORDGRANVILLESDINNERPARTY
        BALQLOON → BALLOON    CATQ → CAT    TAQXQI → TAQXQI (unchanged: X is G here)
    Invariants
        - output length = input length − number of removed F's;
        - if s contains neither F nor G: clean(prepare(s, F), F) = s with J → I;
        - this is a heuristic (a real "…AFA…" in the text is also removed); the outputs are
          labelled as such (plaintext_clean.txt header, SPEC §10.2.3).

    Pseudocode
        pairs ← the digraphs of prepared: (prepared[2k], prepared[2k + 1]) for k = 0, 1, …
        out ← empty list
        FOR k FROM 0 TO number of pairs − 1 DO
            (a, b) ← pairs[k]
            append a to out
            IF NOT ( b = filler AND k + 1 < number of pairs
                     AND first letter of pairs[k + 1] = a ) THEN
                append b to out
            END
        END
        IF out is not empty AND its last letter = filler THEN remove that last letter END
        RETURN out joined into one string


    Hints
        - Decide on the ORIGINAL digraphs (positions 2k, 2k + 1), not on the text after
          earlier removals: removing a letter shifts all later positions.
        - Rule 1 needs a = first letter of the NEXT pair, which is exactly the situation that
          K03 created (a, F) + (a, …).
        - Rule 2 is applied once, after rule 1.
        - Compare with the parameter F only; G needs no code here (it is never removed).

    What changed (02b)
        New parameter `filler` (default "X"). In the current body, replace the literal 'X'
        in the rule-1 test (b equal to 'X') and the literal 'X' in the rule-2 test (last
        letter equal to 'X') by the parameter `filler`. Nothing else changes; with F = X
        the results are unchanged.

    Complexity: O(len(prepared)).
    References: SPEC.md §4.2, §5.10 (change 02b), §10.2.3; ASSUMPTIONS.md B5;
    docs/PLAYFAIR_MODEL.md §3, §5; DECISIONS.md S01-S03.
    """

    pairs = [
        (prepared[k], prepared[k + 1])
        for k in range(0, len(prepared), 2)
    ]
    out = []

    number_of_pairs = len(pairs)

    for k in range(number_of_pairs):
        a, b = pairs[k]
        out.append(a)
        if not (
                b == filler
                and k + 1 < number_of_pairs
                and pairs[k + 1][0] == a
        ):
            out.append(b)


    if out and out[-1] == filler:
        out.pop()

    return ''.join(out)


