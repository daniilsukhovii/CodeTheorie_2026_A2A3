"""Morse and ciphertext validation (infra): SPEC_ADFGVX §5.2, §10.2, §12.10; answers QX10,
QX16; clarification C2; decision E2; D35. Trap cases [S XD9]-[S XD12].
"""

import random

import pytest

from src.adfgvx.check import validate_ciphertext
from src.adfgvx.morse import InputFormat, detect_format, encode_morse
from src.common.errors import InputError

WS = "removed {} whitespace characters from the Morse input"
EMPTY = "removed {} empty Morse token(s) ('//' or a leading '/')"
UNKNOWN = ("unknown Morse code '{}' (token {}); allowed: A .- D -.. F ..-. G --. V ...- "
           "X -..-")


@pytest.mark.parametrize(("raw", "fmt"), [
    ("", InputFormat.LETTERS), ("   \n", InputFormat.LETTERS), ("DXGX", InputFormat.LETTERS),
    ("-..", InputFormat.MORSE), ("///", InputFormat.MORSE), (" -.. -..- ", InputFormat.MORSE),
    ("-.. x", InputFormat.LETTERS),
])
def test_format_detection(raw: str, fmt: InputFormat) -> None:
    """[S XA3 (a)] — SPEC_ADFGVX §10.2."""
    assert detect_format(raw) is fmt


@pytest.mark.parametrize(("raw", "text", "mode", "warnings"), [
    # [S XD11]
    ("-.. / -..- / --. / -..-", "DXGX", "slash", (WS.format(6),)),
    ("-..//-..-/--./-..-/", "DXGX", "slash", (EMPTY.format(1),)),
    # space mode (clarification C2)
    ("-.. -..- --. -..-", "DXGX", "space", ()),
    ("  -..   -..-\t--.\n-..-  \n", "DXGX", "space", ()),
    # slash mode: terminator and outer whitespace silent (answer QX16, C2, decision E2)
    ("-../-..-/--./-..-/", "DXGX", "slash", ()),
    ("-../-..-/--./-..-/\n", "DXGX", "slash", ()),
    ("-../-..-/--./-..-/   ", "DXGX", "slash", ()),
    ("-../-..-\n", "DX", "slash", ()),
    ("  -../-..-/", "DX", "slash", ()),
    ("\t-../-..-  ", "DX", "slash", ()),
    # inner whitespace: one warning with the count of the inner whitespace (decision E2)
    ("-../ -..-", "DX", "slash", (WS.format(1),)),
    (" -../\t\n-..-/ ", "DX", "slash", (WS.format(2),)),
    # empty tokens
    ("/-../-..-", "DX", "slash", (EMPTY.format(1),)),
    ("-../-..-//", "DX", "slash", (EMPTY.format(1),)),
    ("-..//-..-//", "DX", "slash", (EMPTY.format(2),)),
    ("/", "", "slash", (EMPTY.format(1),)),
    ("/ -..//-..-", "DX", "slash", (WS.format(1), EMPTY.format(2))),
])
def test_morse_cases(raw: str, text: str, mode: str, warnings: tuple[str, ...]) -> None:
    """[S XD11], answers QX10/QX16, clarification C2, decision E2, D35 — SPEC_ADFGVX §10.2."""
    v = validate_ciphertext(raw)
    assert (v.text, v.format, v.morse_mode, v.warnings) == (text, InputFormat.MORSE, mode,
                                                            warnings)


def test_morse_counts() -> None:
    """SPEC_ADFGVX §4.8: tokens, empty tokens, terminator, removed whitespace."""
    v = validate_ciphertext(" -..//-..- /--./-..-/\n")
    assert (v.tokens, v.empty_tokens, v.terminator, v.removed_whitespace) == (4, 1, True, 1)
    v = validate_ciphertext("-.. -..-")
    assert (v.tokens, v.empty_tokens, v.terminator, v.removed_whitespace) == (2, 0, False, 0)


@pytest.mark.parametrize(("raw", "token", "number"), [
    ("-../-..-/.../-..-/", "...", 3),  # [S XD12]
    ("-..//.../-..-", "...", 3),  # empty tokens keep their number (D21, D35)
    ("-.. -..-/--./-..-", "-..-..-", 1),  # C2: the space is removed, codes are joined
    ("-.. ... -..- --.", "...", 2),  # space mode
])
def test_unknown_code(raw: str, token: str, number: int) -> None:
    """[S XD12], clarification C2, D35 — SPEC_ADFGVX §10.2."""
    with pytest.raises(InputError) as info:
        validate_ciphertext(raw)
    assert str(info.value) == UNKNOWN.format(token, number)


@pytest.mark.parametrize(("raw", "count"), [("DXGXF", 5), ("-../-..-/--./", 3),
                                            ("-.. -..- --.", 3)])
def test_odd_length(raw: str, count: int) -> None:
    """[S XD10] — SPEC_ADFGVX §10.2 step L3."""
    with pytest.raises(InputError) as info:
        validate_ciphertext(raw)
    assert str(info.value) == (f"the ciphertext has an odd number of letters ({count}); an "
                               "ADFGVX ciphertext has even length")
    assert len(validate_ciphertext(raw, require_even=False).text) == count


def test_misprinted_course_ciphertext() -> None:
    """[S XD9] — SPEC_ADFGVX §10.2 step 1: the error wins over the whitespace warning."""
    with pytest.raises(InputError) as info:
        validate_ciphertext("DXGX FFDG GXGG VVVG VGFG CDFA AAXA")
    assert str(info.value) == ("'C' at position 26 is not an ADFGVX letter (A D F G V X) or "
                               "Morse code")


def test_letters_warnings() -> None:
    """SPEC_ADFGVX §10.2 letters steps 2-3 (change 12, decision S08): leading and trailing
    whitespace is removed silently; inner whitespace gives the warning with its count."""
    v = validate_ciphertext("dxgx FFDG\n")
    assert v.text == "DXGXFFDG" and v.format is InputFormat.LETTERS
    assert v.warnings == ("removed 1 whitespace characters from the ciphertext",
                          "converted 4 lower-case letters to upper case")
    assert v.removed_whitespace == 1
    assert validate_ciphertext("").text == "" and validate_ciphertext("  ").text == ""
    assert validate_ciphertext("  ").warnings == ()


@pytest.mark.parametrize("raw", ["DXGXFFDG\n", "  DXGXFFDG", "\tDXGXFFDG \r\n", "DXGXFFDG"])
def test_letters_outer_whitespace_is_silent(raw: str) -> None:
    """SPEC_ADFGVX §10.2 letters step 2 (change 12, decision S08, AUD3-11): a letters file
    with a final newline (as written by ``encrypt -o`` or ``morse -o``) gives no warning."""
    v = validate_ciphertext(raw)
    assert v.text == "DXGXFFDG" and v.warnings == () and v.removed_whitespace == 0


@pytest.mark.parametrize(("raw", "count"), [(" DX GX\n", 1), ("DX GX\tFF\n\nDG\n", 4),
                                            ("\nD X G X\n", 3)])
def test_letters_inner_whitespace_warns(raw: str, count: int) -> None:
    """SPEC_ADFGVX §10.2 letters step 2 (change 12): whitespace between the first and the
    last letter is still removed with the warning, counted without the outer whitespace."""
    v = validate_ciphertext(raw)
    assert v.warnings == (f"removed {count} whitespace characters from the ciphertext",)
    assert v.removed_whitespace == count


def test_encoder_and_round_trip() -> None:
    """D24 — SPEC_ADFGVX §5.2, §12.10: DXGX → -../-..-/--./-..-/; round trip."""
    assert encode_morse("DXGX") == "-../-..-/--./-..-/"
    assert encode_morse("") == ""
    rng = random.Random(7)
    for _ in range(50):
        letters = "".join(rng.choice("ADFGVX") for _ in range(rng.randint(1, 40)))
        v = validate_ciphertext(encode_morse(letters), require_even=False)
        assert v.text == letters and v.warnings == () and v.terminator
