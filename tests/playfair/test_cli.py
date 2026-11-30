"""CLI: trap cases of dev_notes/TRAPCASES.md (SPEC §11.11) and CLI infrastructure (§9, §10, §11.12).

Kernel tests cite [S D#]: their expected values come from dev_notes/TRAPCASES.md and are
verified by the student (answer Q18).
"""

from pathlib import Path

import pytest

from src.playfair import cli
from tests import fakes


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = cli.main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def krun(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """``run`` for kernel tests: a missing kernel surfaces as NotImplementedError."""
    code, out, err = run(capsys, *argv)
    fakes.reraise_stub_exit(code, err)
    return code, out, err


KW = ("--keyword", "PALMERSTON")


# ------------------------------------------------------------- kernel trap cases (CLI)

@pytest.mark.kernel
@pytest.mark.parametrize(("plain", "cipher", "case"), [
    ("BALLOON", "CPTLMTNR", "D1"), ("TAXXI", "SLYKWK", "D2"), ("BOX", "FRYK", "D3"),
    ("JIJ", "KWKWKW", "D4"), ("balloon", "CPTLMTNR", "D5b"), ("BAL LOON", "CPTLMTNR", "D5b"),
    ("", "", "D6"),
])
def test_encrypt_traps(capsys: pytest.CaptureFixture[str], plain: str, cipher: str,
                       case: str) -> None:
    """[S D1] [S D2] [S D3] [S D4] [S D5] [S D6] — SPEC §11.11."""
    code, out, err = krun(capsys, "encrypt", *KW, plain)
    assert (code, out, err) == (0, cipher + "\n", ""), case


@pytest.mark.kernel
@pytest.mark.parametrize(("cipher", "plain", "warning", "case"), [
    ("HERHM", "UPPB", "Warning: ciphertext has odd length (5 letters); dropped the last "
     "letter 'M'", "D7"),
    ("HEJA", "UPCW", "Warning: ciphertext contains 1 J; replaced by I", "D8"),
    ("he rh ma", "UPPBLP", None, "D10"),
])
def test_decrypt_traps(capsys: pytest.CaptureFixture[str], cipher: str, plain: str,
                       warning: str | None, case: str) -> None:
    """[S D7] [S D8] [S D10] — SPEC §11.11."""
    code, out, err = krun(capsys, "decrypt", *KW, cipher)
    assert code == 0 and out == plain + "\n", case
    assert err.strip() == (warning or "")


@pytest.mark.kernel
def test_keyword_jupiterj_verbose(capsys: pytest.CaptureFixture[str]) -> None:
    """[S D11] — SPEC §11.11."""
    code, _out, err = krun(capsys, "encrypt", "--keyword", "JUPITERJ", "-v", "AB")
    assert code == 0 and "IUPTERABCDFGHKLMNOQSVWXYZ" in err


@pytest.mark.kernel
@pytest.mark.parametrize("key", ["PALMERSTONBCDFGHIKQUVWXY", "PALMERSTONBCDFGHIKQUVWXYP",
                                 "PALMERSTONBCDFGHJKQUVWXYZ"])
def test_key_normalisation(capsys: pytest.CaptureFixture[str], key: str) -> None:
    """[S D12] — SPEC §9.3, §11.11: same result as the keyword, plus a warning."""
    code, out, err = krun(capsys, "encrypt", "--key", key, "BALLOON")
    assert code == 0 and out == "CPTLMTNR\n"
    assert err.strip() == ("Warning: key normalised to PALMERSTONBCDFGHIKQUVWXYZ (J→I, "
                           "repeated letters removed, missing letters appended)")


@pytest.mark.kernel
def test_equivalent_square(capsys: pytest.CaptureFixture[str]) -> None:
    """[S D13] — SPEC §11.11."""
    code, out, _ = krun(capsys, "decrypt", "--key", "VWXYZPALMERSTONBCDFGHIKQU",
                       "MTTBBNESWHTLMPTCUSGNBRPSOX")
    assert code == 0 and out == "LORDGRANVILXLESDINNERPARTY\n"


@pytest.mark.kernel
def test_decrypt_clean(capsys: pytest.CaptureFixture[str]) -> None:
    """[S B5] — SPEC §10.1 --clean."""
    _code, out, _ = krun(capsys, "decrypt", *KW, "--clean", "MTTBBNESWHTLMPTCUSGNBRPSOX")
    assert out == "LORDGRANVILXLESDINNERPARTY\nclean (heuristic): LORDGRANVILLESDINNERPARTY\n"


@pytest.mark.kernel
def test_golden_vector_via_cli(capsys: pytest.CaptureFixture[str]) -> None:
    """[M §6] — SPEC §9.1 (apostrophe rejected, answer Q10, so the letters-only form)."""
    _code, out, _ = krun(capsys, "encrypt", *KW, "LORDGRANVILLESDINNERPARTY")
    assert out == "MTTBBNESWHTLMPTCUSGNBRPSOX\n"


# ------------------------------------------------------- infrastructure (no kernels)

def test_d5_plaintext_error(capsys: pytest.CaptureFixture[str]) -> None:
    """[S D5]: exact message, exit 3 (validated before any kernel)."""
    code, out, err = run(capsys, "encrypt", *KW, "Één ijsje, a.u.b.!")
    assert (code, out) == (3, "")
    assert err == "Error: accents, punctuation, numbers are not allowed in plaintext\n"


@pytest.mark.parametrize("text", ["Lord Granville's dinner party", "ABC1", "A-B"])
def test_punctuation_and_digits_rejected(capsys: pytest.CaptureFixture[str], text: str) -> None:
    """Answer Q10: an apostrophe is punctuation; SPEC §9.1."""
    code, _, err = run(capsys, "encrypt", *KW, text)
    assert code == 3 and "not allowed in plaintext" in err


def test_d9_equal_pair_error(capsys: pytest.CaptureFixture[str]) -> None:
    """[S D9]: exit 3 before any kernel is called."""
    code, out, err = run(capsys, "decrypt", *KW, "EEHE")
    assert (code, out) == (3, "")
    assert err == ("Error: ciphertext digraph 1 ('EE', letters 1–2) has two equal letters; "
                   "not a Playfair ciphertext\n")


def test_key_with_non_letters(capsys: pytest.CaptureFixture[str]) -> None:
    """Answer Q11: non-letters in a key are an error."""
    code, _, err = run(capsys, "encrypt", "--key", "PALM3RSTON", "AB")
    assert code == 3 and err == "Error: key may contain only letters\n"


def test_key_normalisation_warning_with_fake(monkeypatch: pytest.MonkeyPatch,
                                             capsys: pytest.CaptureFixture[str]) -> None:
    """D07, answer Q11: --key that changes → warning; --keyword → no warning."""
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.fake_kernels)
    code, out, err = run(capsys, "encrypt", "--key", "abc", "AB")
    assert code == 0 and out == "AB\n"
    assert err.startswith("Warning: key normalised to PALMERSTONBCDFGHIKQUVWXYZ")
    code, _, err = run(capsys, "encrypt", "--keyword", "abc", "AB")
    assert code == 0 and err == ""


def test_usage_errors(capsys: pytest.CaptureFixture[str]) -> None:
    assert run(capsys, "encrypt", "AB")[0] == 2  # no key
    assert run(capsys, "encrypt", "--key", "A", "--keyword", "B", "AB")[0] == 2
    assert run(capsys, "bogus")[0] == 2


def test_input_file_errors(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"AB\xff")
    code, _, err = run(capsys, "encrypt", *KW, "-i", str(bad))
    assert code == 3 and err == f"Error: {bad} is not valid UTF-8\n"
    code, _, err = run(capsys, "decrypt", *KW, "-i", str(tmp_path / "missing.txt"))
    assert code == 3 and "cannot read" in err


def test_stub_kernel_maps_to_exit_5(monkeypatch: pytest.MonkeyPatch,
                                    capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC §8.7: a stub reached by encrypt/decrypt → exit 5 with its name."""
    from dataclasses import replace

    kernels = replace(fakes.fake_kernels(), prepare_plaintext=fakes.stub("prepare_plaintext"))
    monkeypatch.setattr(cli, "KERNEL_FACTORY", lambda: kernels)
    code, _, err = run(capsys, "encrypt", *KW, "AB")
    assert code == 5
    assert err == ("Error: student kernel 'prepare_plaintext' (K03, "
                   "src/playfair/prepare.py) is not implemented yet\n")


def test_check_facts(capsys: pytest.CaptureFixture[str]) -> None:
    """Answer Q12: validation + facts of [M §7] (no attack)."""
    from tests.conftest import OPGAVE2

    code, out, _ = run(capsys, "check", str(OPGAVE2))
    assert code == 0
    assert "letters: 3404" in out and "index of coincidence: 0.0537" in out
    assert "distinct digraphs: 298 of 600" in out


def test_check_reencryption_with_fakes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    """[S C5] plumbing with a fake (echo) encryption: OK and MISMATCH, exit 0 / 1."""
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.fake_kernels)
    ct = tmp_path / "c.txt"
    ct.write_text("ABCDEF\n")
    good = tmp_path / "p.txt"
    good.write_text("ABCDEF\n")
    bad = tmp_path / "q.txt"
    bad.write_text("ABCDEG\n")
    code, out, _ = run(capsys, "check", str(ct), "--key", "PALMERSTON", "--plaintext", str(good))
    assert code == 0 and out.endswith("re-encryption: OK\n")
    code, out, _ = run(capsys, "check", str(ct), "--key", "PALMERSTON", "--plaintext", str(bad))
    assert code == 1 and out.endswith("re-encryption: MISMATCH at digraph 3\n")
    assert run(capsys, "check", str(ct), "--key", "PALMERSTON")[0] == 2


def test_check_rejected_plaintext_message(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    """AUD-15: a ValueError without message from encrypt_prepared gives no empty ": "."""
    from dataclasses import replace

    kernels = replace(fakes.fake_kernels(), encrypt_prepared=fakes.messageless_value_error)
    monkeypatch.setattr(cli, "KERNEL_FACTORY", lambda: kernels)
    ct = tmp_path / "c.txt"
    ct.write_text("ABCDEF\n")
    plain = tmp_path / "p.txt"
    plain.write_text("ABCDE\n")
    code, _, err = run(capsys, "check", str(ct), "--key", "PALMERSTONBCDFGHIKQUVWXYZ",
                       "--plaintext", str(plain))
    assert code == 1
    assert err == ("Error: re-encryption: MISMATCH (plaintext is not a prepared "
                   "plaintext)\n")


# ------------------------------------------------------------- --filler (change 02b)

FILLER_ERROR = "Error: --filler must be one letter A-Z except J\n"


@pytest.mark.parametrize("command", [
    ("encrypt", *KW, "AB"),
    ("decrypt", *KW, "--clean", "AB"),
    ("solve", "assignment/02-OPGAVE-playfair.txt"),
])
@pytest.mark.parametrize("bad", ["J", "j", "XY", "1", "", "-", "Ä", "ı"])
def test_filler_validation(monkeypatch: pytest.MonkeyPatch,
                           capsys: pytest.CaptureFixture[str], command: tuple[str, ...],
                           bad: str) -> None:
    """SPEC §10.1 (change 02b): --filler accepts one letter of PLAYFAIR25; else exit 2
    before any kernel, any data or any output directory is touched."""
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.fake_kernels)
    monkeypatch.setattr(cli, "PREFLIGHT", None)
    code, out, err = run(capsys, *command, f"--filler={bad}")
    assert (code, out, err) == (2, "", FILLER_ERROR)


def test_filler_reaches_prepare(monkeypatch: pytest.MonkeyPatch,
                                capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC §10.1 (change 02b): encrypt passes the filler (upper-cased) to K03; the
    default is X (fake K03 echoes the filler it received)."""
    from dataclasses import replace

    kernels = replace(fakes.fake_kernels(), prepare_plaintext=fakes.filler_echo_prepare)
    monkeypatch.setattr(cli, "KERNEL_FACTORY", lambda: kernels)
    assert run(capsys, "encrypt", *KW, "--filler", "q", "AB")[:2] == (0, "ABQ\n")
    assert run(capsys, "encrypt", *KW, "--filler", "Z", "AB")[:2] == (0, "ABZ\n")
    assert run(capsys, "encrypt", *KW, "AB")[:2] == (0, "ABX\n")


def test_filler_reaches_clean(monkeypatch: pytest.MonkeyPatch,
                              capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC §10.1 (change 02b): decrypt --clean passes the filler to K20; default X."""
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.fake_kernels)
    code, out, _ = run(capsys, "decrypt", *KW, "--clean", "--filler", "q", "AB")
    assert code == 0 and out == "AB\nclean (heuristic): ab<Q>\n"
    code, out, _ = run(capsys, "decrypt", *KW, "--clean", "AB")
    assert code == 0 and out == "AB\nclean (heuristic): ab<X>\n"
    code, out, _ = run(capsys, "decrypt", *KW, "--filler", "Q", "AB")  # no --clean: unused
    assert code == 0 and out == "AB\n"


@pytest.mark.kernel
@pytest.mark.parametrize(("plain", "cipher"), [
    ("BALLOON", "CPMKMTNR"), ("TAQQI", "SLKYUK"), ("BOQ", "FRKY"), ("CAT", "ISOK"),
    ("LORDGRANVILLESDINNERPARTY", "MTTBBNESWHMKMPTCUSGNBRPSOX"), ("balloon", "CPMKMTNR"),
])
def test_encrypt_with_filler_q(capsys: pytest.CaptureFixture[str], plain: str,
                               cipher: str) -> None:
    """SPEC §5.3/§5.10 (change 02b), §11.11: encrypt --filler Q (lower case q accepted)."""
    code, out, err = krun(capsys, "encrypt", *KW, "--filler", "q", plain)
    assert (code, out, err) == (0, cipher + "\n", "")


@pytest.mark.kernel
@pytest.mark.parametrize(("cipher", "prepared", "clean"), [
    ("CPMKMTNR", "BALQLOON", "BALLOON"),
    ("ISOK", "CATQ", "CAT"),
    ("SLKYUK", "TAQXQI", "TAQXQI"),
    ("MTTBBNESWHMKMPTCUSGNBRPSOX", "LORDGRANVILQLESDINNERPARTY", "LORDGRANVILLESDINNERPARTY"),
])
def test_decrypt_clean_with_filler_q(capsys: pytest.CaptureFixture[str], cipher: str,
                                     prepared: str, clean: str) -> None:
    """SPEC §5.3/§5.10 (change 02b), §11.11: decrypt --clean --filler Q."""
    code, out, _ = krun(capsys, "decrypt", *KW, "--clean", "--filler", "Q", cipher)
    assert code == 0 and out == f"{prepared}\nclean (heuristic): {clean}\n"
