"""Plaintext preparation and heuristic clean-up — student kernels K03, K20 (SPEC.md §4.2)."""


# STUDENT KERNEL
def prepare_plaintext(letters: str) -> str:
    """K03 — prepare a plaintext for Playfair encryption: J → I, fillers, padding.

    Contract
        letters : string over A-Z (J allowed), already normalised by the CLI (SPEC §9.1:
                  whitespace removed, upper case, no other characters). May be empty.
        returns : the prepared text, read as consecutive digraphs (pairs) 0-1, 2-3, …
    Rules [M §3, S A2]
        1. Replace every J by I (FIRST, before forming pairs).
        2. Read left to right. Let a be the next unread letter.
           - no letter follows a      → emit (a, F) and stop       (padding)
           - b = next letter, b ≠ a   → emit (a, b), advance by 2
           - b = a                    → emit (a, F), advance by 1   (b starts the NEXT pair)
        3. Filler F is X — except when a = X, then F is Q [S A2]. This holds both for a
           doubled letter (XX → XQ, continue at the second X) and for padding (…X at an odd
           end → XQ).
    Examples
        LORDGRANVILLESDINNERPARTY → LORDGRANVILXLESDINNERPARTY
                                    (LO RD GR AN VI LX LE SD IN NE RP AR TY)
        WISKUNDEISLEUK            → WISKUNDEISLEUK
        AARDRIJKSKUNDEOOK         → AXARDRIXIKSKUNDEOXOK         (I J counts as a doubled letter!)
        BALLOON → BALXLOON    TAXXI → TAXQXI    BOX → BOXQ    JIJ → IXIXIX    "" → ""
    Invariants
        - even length; no J; no pair (a, a);
        - deleting the inserted fillers gives back the input with J → I;
        - only equal letters INSIDE ONE PAIR are separated: in …DINNER… the split is
          SD IN NE, so no X goes between the two N [M §3].

    Pseudocode
        s ← letters with every 'J' replaced by 'I'
        out ← empty list ; i ← 0
        WHILE i < length(s) DO
            a ← s[i]
            IF a = 'X' THEN filler ← 'Q' ELSE filler ← 'X' END
            IF i + 1 = length(s) THEN                     ⟵ a is the last letter
                append a, filler to out ; i ← i + 1
            ELSE IF s[i + 1] = a THEN                     ⟵ doubled letter inside the pair
                append a, filler to out ; i ← i + 1       ⟵ advance by ONE
            ELSE
                append a, s[i + 1] to out ; i ← i + 2
            END
        END
        RETURN out joined into one string
    Hints
        - Think in PAIRS, not in letters: the doubled-letter check compares the two letters
          that would form the current pair, not every neighbouring pair of letters.
          "Insert X between every double letter" is wrong (it would change DINNER).
        - After a filler, advance by ONE letter: the second of the two equal letters starts
          the next pair (BALLOON: BA, LX, LO, ON).
        - The filler choice depends on a (the first letter of the pair), so XX gives XQ, and
          an X left alone at the end gives XQ too.
        - Build a list and join once; string concatenation in a loop is quadratic.

    Complexity: O(len(letters)).
    References: SPEC.md §4.2, §5.3, §11.2, §11.11 (D1-D4, D6); docs/PLAYFAIR_MODEL.md §3, §6;
    course notes [N] ch. 1, Example 1.3, pp. 19-21 ("dubbele letters wel scheiden");
    slides [L] les 1, slide 18 ("Bij oneven aantal letters: extra X achteraan");
    ASSUMPTIONS.md A2, D1-D4, D6.
    """

    s = letters.replace("J", "I")
    out = []
    i = 0
    while i < len(s):
        a = s[i]
        filler = 'Q' if a == 'X' else 'X'
        out.append(a)

        if i + 1 == len(s):
            out.append(filler)
            i += 1
        elif s[i + 1] == a:
            out.append(filler)
            i += 1
        else:
            out.append(s[i + 1])
            i += 2

    return ''.join(out)




# STUDENT KERNEL
def clean_plaintext(prepared: str) -> str:
    """K20 — HEURISTIC clean-up of a prepared/decrypted plaintext [S B5].

    Contract
        prepared : A-Z text of even length (a decryption, read as digraphs 0-1, 2-3, …).
        returns  : a (possibly) shorter string with these X's removed:
                   1. for every digraph i that is (a, X) and whose next digraph i + 1
                      starts with the same letter a, remove that X;
                   2. if the text then ends in X, remove that final X.
                   No other change: I is NOT turned back into J, a Q filler of A2 is NOT
                   removed (answer Q08).
    Examples
        LORDGRANVILXLESDINNERPARTY → LORDGRANVILLESDINNERPARTY
        AXARDRIXIKSKUNDEOXOK       → AARDRIIKSKUNDEOOK
        BALXLOON → BALLOON    CATX → CAT    TAXQXI → TAXQXI (unchanged)
    Invariants
        - output length = input length − number of removed X's;
        - this is a heuristic (a real "…AXA…" in the text is also removed); the outputs are
          labelled as such (plaintext_clean.txt header, SPEC §10.2.3).

    Pseudocode
        pairs ← the digraphs of prepared: (prepared[2k], prepared[2k + 1]) for k = 0, 1, …
        out ← empty list
        FOR k FROM 0 TO number of pairs − 1 DO
            (a, b) ← pairs[k]
            append a to out
            IF NOT ( b = 'X' AND k + 1 < number of pairs AND first letter of pairs[k + 1] = a ) THEN
                append b to out
            END
        END
        IF out is not empty AND its last letter = 'X' THEN remove that last letter END
        RETURN out joined into one string


    Hints
        - Decide on the ORIGINAL digraphs (positions 2k, 2k + 1), not on the text after
          earlier removals: removing a letter shifts all later positions.
        - Rule 1 needs a = first letter of the NEXT pair, which is exactly the situation that
          K03 created (a, X) + (a, …).
        - Rule 2 is applied once, after rule 1.

    Complexity: O(len(prepared)).
    References: SPEC.md §4.2, §5.10, §10.2.3; ASSUMPTIONS.md B5; docs/PLAYFAIR_MODEL.md §3, §5.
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
                b == 'X'
                and k + 1 < number_of_pairs
                and pairs[k + 1][0] == a
        ):
            out.append(b)


    if out and out[-1] == 'X':
        out.pop()

    return ''.join(out)


