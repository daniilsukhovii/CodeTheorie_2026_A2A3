"""Facts of the Opgave 3 file (infra, not kernel): SPEC_ADFGVX §12.8; docs/ADFGVX_MODEL.md §7.

Only reading, converting (``morse``) and validating (``check``) the file; no search, no
digram statistic, nothing key-dependent (CLAUDE.md).
"""

from pathlib import Path

import pytest

from src.adfgvx import cli
from src.adfgvx.check import ciphertext_facts, first_mismatch, validate_ciphertext
from src.adfgvx.morse import InputFormat
from tests.adfgvx import fakes
from tests.adfgvx.conftest import OPGAVE3, SQ


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = cli.main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def test_opgave3_validation() -> None:
    """Answer QX16, clarification C2 — SPEC_ADFGVX §12.8: no warning at all."""
    v = validate_ciphertext(OPGAVE3.read_text(encoding="utf-8"))
    assert v.format is InputFormat.MORSE and v.morse_mode == "slash"
    assert (v.original_length, v.tokens, v.terminator) == (14096, 3466, True)
    assert (v.empty_tokens, v.removed_whitespace, v.warnings) == (0, 0, ())


def test_opgave3_facts() -> None:
    """docs/ADFGVX_MODEL.md §7 — SPEC_ADFGVX §12.8."""
    f = ciphertext_facts(validate_ciphertext(OPGAVE3.read_text(encoding="utf-8")))
    assert (f.letters, f.symbols, f.mod5) == (3466, 1733, 1)
    assert f.counts == {"A": 1196, "D": 650, "F": 621, "G": 192, "V": 423, "X": 384}
    assert list(f.mod_l.values()) == [0, 0, 1, 2, 1, 4, 1, 2, 1, 6]


def test_check_cli_on_opgave3(capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §11.1, §12.8: the facts and no `Warning:` on stderr."""
    code, out, err = run(capsys, "check", str(OPGAVE3))
    assert code == 0 and "Warning:" not in err and err == ""
    assert out.splitlines() == [
        "format: morse (slash mode)", "characters: 14096", "Morse tokens: 3466",
        "empty tokens removed: 0", "final '/' terminator: yes", "letters: 3466",
        "symbols: 1733", "counts: A 1196  D 650  F 621  G 192  V 423  X 384", "N mod 5: 1",
        "N mod L (L = 1..10): 0 0 1 2 1 4 1 2 1 6"]


def test_morse_round_trip_of_opgave3(capsys: pytest.CaptureFixture[str]) -> None:
    """D24 — SPEC_ADFGVX §11.1, §12.8: morse → letters → morse gives the file content."""
    content = OPGAVE3.read_text(encoding="utf-8")
    code, letters, err = run(capsys, "morse", "-i", str(OPGAVE3))
    assert code == 0 and err == "" and len(letters.strip()) == 3466
    code, morse, err = run(capsys, "morse", letters.strip())
    assert code == 0 and err == ""
    assert morse.rstrip("\n") == content.rstrip("\n")


# --------------------------------------------- re-encryption check (fakes, infra)

@pytest.fixture
def cipher_file(tmp_path: Path) -> Path:
    path = tmp_path / "cipher.txt"
    path.write_text(fakes.FAKE_CIPHERTEXT)
    return path


@pytest.fixture
def plain_file(tmp_path: Path) -> Path:
    path = tmp_path / "plain.txt"
    path.write_text("A" * fakes.FAKE_SYMBOLS + "\n")
    return path


def test_check_reencryption_ok(monkeypatch: pytest.MonkeyPatch, cipher_file: Path,
                               plain_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """[S XC5] — SPEC_ADFGVX §11.1 (fake kernels)."""
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.default_fake_kernels)
    code, out, _ = run(capsys, "check", str(cipher_file), "--square", SQ, "--order", "2 1",
                       "--plaintext", str(plain_file))
    assert code == 0 and out.splitlines()[-1] == "re-encryption: OK"


def test_check_reencryption_mismatch(monkeypatch: pytest.MonkeyPatch, cipher_file: Path,
                                     plain_file: Path,
                                     capsys: pytest.CaptureFixture[str]) -> None:
    """[S XC5] — SPEC_ADFGVX §11.1, §12.10: a mismatch → exit 1."""
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.mismatch_fake_kernels)
    code, out, _ = run(capsys, "check", str(cipher_file), "--square", SQ, "--keyword",
                       "DEUTSCH", "--plaintext", str(plain_file))
    assert code == 1 and out.splitlines()[-1] == "re-encryption: MISMATCH at letter 1"


def test_check_usage_errors(cipher_file: Path, plain_file: Path, tmp_path: Path,
                            capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §11.1: --result excludes the key options; the key options go together."""
    assert run(capsys, "check", str(cipher_file), "--square", SQ)[0] == 2
    assert run(capsys, "check", str(cipher_file), "--result", str(tmp_path), "--square",
               SQ)[0] == 2
    assert run(capsys, "check", str(cipher_file), "--result", str(tmp_path))[0] == 3


def test_first_mismatch() -> None:
    assert first_mismatch("ADFG", "ADFG") is None
    assert first_mismatch("ADFG", "ADXG") == 3
    assert first_mismatch("AD", "ADF") == 3


def test_check_letters_file_with_final_newline(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §10.2 letters step 2 (change 12, decision S08, AUD3-11): the output of
    ``morse`` (letters + final newline) read back by ``check`` gives no warning; an inner
    space still warns."""
    path = tmp_path / "letters.txt"
    path.write_text(fakes.FAKE_CIPHERTEXT + "\n")
    code, _, err = run(capsys, "check", str(path))
    assert code == 0 and "Warning" not in err
    path.write_text(fakes.FAKE_CIPHERTEXT[:4] + " " + fakes.FAKE_CIPHERTEXT[4:] + "\n")
    code, _, err = run(capsys, "check", str(path))
    assert code == 0
    assert "Warning: removed 1 whitespace characters from the ciphertext" in err
