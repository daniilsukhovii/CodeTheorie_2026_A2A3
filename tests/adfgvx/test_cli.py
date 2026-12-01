"""CLI: trap cases of dev_notes/TRAPCASES.md XD1-XD13 (SPEC_ADFGVX §12.9) and CLI
infrastructure (§11, §12.10).

Kernel tests cite [S XD#]; their expected values come from dev_notes/TRAPCASES.md and are
verified by the student. Infrastructure trap cases (errors detected before any kernel) are
not marked ``kernel``.
"""

import subprocess
import sys
from pathlib import Path

import pytest

from src.adfgvx import cli
from tests import fakes as shared_fakes
from tests.adfgvx import fakes
from tests.adfgvx.conftest import REPO, SQ

KEY = ("--square", SQ, "--keyword", "DEUTSCH")
UNKNOWN = ("Error: unknown Morse code '...' (token 3); allowed: A .- D -.. F ..-. G --. "
           "V ...- X -..-")


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = cli.main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def krun(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """``run`` for kernel tests: a missing kernel surfaces as NotImplementedError."""
    code, out, err = run(capsys, *argv)
    shared_fakes.reraise_stub_exit(code, err)
    return code, out, err


# ------------------------------------------------------------- kernel trap cases

@pytest.mark.kernel
@pytest.mark.parametrize(("argv", "cipher", "case"), [
    ((*KEY, "ATTACK AT 1200"), "VGXGVXVVDVVGVVXAVVAVXGAV", "XD1"),
    (("--square", SQ, "--keyword", "OSYMANDIAS", "PRODUCTCIPHERS"),
     "VDAXFVXXFFGGVADGGFDVGGGAGAXG", "XD2"),
    ((*KEY, ""), "", "XD3"),
    ((*KEY, "Product ciphers!"), "DXGXFFDGGXGGVVVGVGFGGDFAAAXA", "XD4"),
    (("--square", SQ, "--keyword", "A", "PRODUCTCIPHERS"), "FGAGVDVFXADGXVDGXFFGVGGAAGXG",
     "XD5"),
    (("--square", SQ, "--order", "2,3,7,6,5,1,4", "PRODUCTCIPHERS"),
     "DXGXFFDGGXGGVVVGVGFGGDFAAAXA", "order"),
])
def test_encrypt_traps(capsys: pytest.CaptureFixture[str], argv: tuple[str, ...],
                       cipher: str, case: str) -> None:
    """[S XD1] [S XD2] [S XD3] [S XD4] [S XD5] — SPEC_ADFGVX §12.9 (silent, [S XA2 (b)])."""
    assert krun(capsys, "encrypt", *argv) == (0, cipher + "\n", ""), case


@pytest.mark.kernel
def test_encrypt_verbose_intermediate(capsys: pytest.CaptureFixture[str]) -> None:
    """[S XD1] — SPEC_ADFGVX §11.1, §12.9: -v prints the intermediate text."""
    code, out, err = krun(capsys, "encrypt", *KEY, "-v", "ATTACK AT 1200")
    assert code == 0 and out == "VGXGVXVVDVVGVVXAVVAVXGAV\n"
    assert "intermediate: GVXVXVGVDGAAGVXVAVVXVVVV" in err
    assert "positions: 2 3 7 6 5 1 4" in err and "    A D F G V X" in err


@pytest.mark.kernel
def test_lower_case_keyword(capsys: pytest.CaptureFixture[str]) -> None:
    """[S XD7] — SPEC_ADFGVX §10.3, §12.9: warning, same ciphertext."""
    code, out, err = krun(capsys, "encrypt", "--square", SQ, "--keyword", "deutsch",
                          "PRODUCTCIPHERS")
    assert (code, out) == (0, "DXGXFFDGGXGGVVVGVGFGGDFAAAXA\n")
    assert err == "Warning: keyword converted to upper case: DEUTSCH\n"


@pytest.mark.kernel
@pytest.mark.parametrize("square", [SQ[:-1], SQ[:-1] + "K", SQ.lower()])
def test_defective_square(capsys: pytest.CaptureFixture[str], square: str) -> None:
    """[S XD8] — SPEC_ADFGVX §10.4, §12.9: repaired with a warning."""
    code, out, err = krun(capsys, "encrypt", "--square", square, "--keyword", "DEUTSCH",
                          "PRODUCTCIPHERS")
    assert (code, out) == (0, "DXGXFFDGGXGGVVVGVGFGGDFAAAXA\n")
    assert err.startswith("Warning: square ") and err.count("\n") == 1


@pytest.mark.kernel
@pytest.mark.parametrize(("raw", "warning"), [
    ("-.. / -..- / --. / -..-",
     "Warning: removed 6 whitespace characters from the Morse input\n"),
    ("-..//-..-/--./-..-/",
     "Warning: removed 1 empty Morse token(s) ('//' or a leading '/')\n"),
    ("-.. -..- --. -..-", ""),  # XD11b: space mode, infra case of the SPEC
])
def test_morse_decrypt_traps(capsys: pytest.CaptureFixture[str], raw: str,
                             warning: str) -> None:
    """[S XD11] (answer QX16, clarification C2) — SPEC_ADFGVX §12.9: 5N."""
    assert krun(capsys, "decrypt", "--square", SQ, "--keyword", "A", raw) == (0, "5N\n",
                                                                              warning)


@pytest.mark.kernel
def test_wrong_key_length_still_decrypts(capsys: pytest.CaptureFixture[str]) -> None:
    """[S XD13] — SPEC_ADFGVX §12.9: no error and no warning."""
    assert krun(capsys, "decrypt", "--square", SQ, "--keyword", "DEUTSC",
                "DXGXFFDGGXGGVVVGVGFGGDFAAAXA") == (0, "XWOPRNCRHA4NAW\n", "")


@pytest.mark.kernel
def test_decrypt_golden_with_morse(capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §5.7, §11.1: the Morse form of the golden ciphertext decrypts too."""
    code, morse, _ = run(capsys, "morse", "DXGXFFDGGXGGVVVGVGFGGDFAAAXA")
    assert code == 0
    assert krun(capsys, "decrypt", *KEY, morse.strip())[:2] == (0, "PRODUCTCIPHERS\n")


@pytest.mark.kernel
def test_commands_work_without_numpy() -> None:
    """Answer QX06 — SPEC_ADFGVX §2.2, §12.10: encrypt and decrypt with the real kernels
    while the import of numpy is blocked."""
    code = (
        "import sys; sys.modules['numpy'] = None\n"
        "from src.adfgvx import cli\n"
        f"a = cli.main(['encrypt', '--square', '{SQ}', '--keyword', 'DEUTSCH', 'PRODUCTCIPHERS'])\n"
        f"b = cli.main(['decrypt', '--square', '{SQ}', '--keyword', 'DEUTSCH', "
        "'DXGXFFDGGXGGVVVGVGFGGDFAAAXA'])\n"
        "sys.exit(max(a, b))\n")
    proc = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True,
                          text=True, check=False)
    shared_fakes.reraise_stub_exit(proc.returncode, proc.stderr)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == "DXGXFFDGGXGGVVVGVGFGGDFAAAXA\nPRODUCTCIPHERS\n"


# ----------------------------------------------- infrastructure trap cases (errors)

@pytest.mark.parametrize(("argv", "message"), [
    (("encrypt", "--square", SQ, "--keyword", "CRYPTOGRAPHY", "PRODUCTCIPHERS"),
     "Error: the keyword is longer than 10 letters (12)\n"),  # XD6
    (("encrypt", "--square", SQ, "--keyword", "DEUTSCH1", "PRODUCTCIPHERS"),
     "Error: a keyword may contain only the letters A-Z; found '1'\n"),  # XD7b
    (("decrypt", *KEY, "DXGX FFDG GXGG VVVG VGFG CDFA AAXA"),
     "Error: 'C' at position 26 is not an ADFGVX letter (A D F G V X) or Morse code\n"),  # XD9
    (("decrypt", *KEY, "DXGXF"), "Error: the ciphertext has an odd number of letters (5); "
     "an ADFGVX ciphertext has even length\n"),  # XD10
    (("decrypt", *KEY, "-../-..-/.../-..-/"), UNKNOWN + "\n"),  # XD12
    (("encrypt", *KEY, "PRICE: 5$"), "Error: plaintext may contain only letters A-Z, digits "
     "0-9, whitespace and punctuation; found '$' at position 9\n"),
    (("encrypt", "--square", "KZ+", "--keyword", "DEUTSCH", "X"),
     "Error: the square may contain only A-Z and 0-9; found '+' at position 3\n"),
    (("encrypt", "--square", SQ, "--order", "1 1", "X"),
     "Error: --order must be a permutation of 1..L with 1 <= L <= 10; got '1 1'\n"),
])
def test_input_errors(capsys: pytest.CaptureFixture[str], argv: tuple[str, ...],
                      message: str) -> None:
    """[S XD6] [S XD7] [S XD9] [S XD10] [S XD12] — SPEC_ADFGVX §10, §12.9: exit 3, only the
    error (no warning, D21)."""
    assert run(capsys, *argv) == (3, "", message)


def test_errors_before_warnings(capsys: pytest.CaptureFixture[str]) -> None:
    """D21: an input with an error prints only the error (lower-case keyword + bad text)."""
    code, _, err = run(capsys, "encrypt", "--square", SQ.lower(), "--keyword", "deutsch",
                       "PRICE $")
    assert code == 3 and "Warning" not in err


def test_key_options_are_required_and_exclusive(capsys: pytest.CaptureFixture[str]) -> None:
    """D23 — SPEC_ADFGVX §10.3: exactly one of --keyword and --order."""
    assert run(capsys, "encrypt", "--square", SQ, "X")[0] == 2
    assert run(capsys, "encrypt", "--square", SQ, "--keyword", "A", "--order", "1", "X")[0] == 2


def test_morse_command(capsys: pytest.CaptureFixture[str]) -> None:
    """D24 — SPEC_ADFGVX §11.1: both directions; odd length allowed; warnings as §10.2."""
    assert run(capsys, "morse", "DXGX") == (0, "-../-..-/--./-..-/\n", "")
    assert run(capsys, "morse", "DXG") == (0, "-../-..-/--./\n", "")
    assert run(capsys, "morse", "-../-..-/--./") == (0, "DXG\n", "")
    assert run(capsys, "morse", "--", "-.. / -..-") == (
        0, "DX\n", "Warning: removed 2 whitespace characters from the Morse input\n")
    assert run(capsys, "morse", "") == (0, "\n", "")
    code, _, err = run(capsys, "morse", "DXGC")
    assert code == 3 and "'C' at position 4" in err


def test_morse_argument_without_double_dash() -> None:
    """A Morse TEXT that starts with '-' is moved behind '--' (argparse would read it as an
    option); option values such as negative numbers are not touched."""
    assert cli.morse_argv(["decrypt", "--keyword", "A", "-.. -..-"]) == [
        "decrypt", "--keyword", "A", "--", "-.. -..-"]
    assert cli.morse_argv(["solve", "f", "--threshold", "-10.5"]) == [
        "solve", "f", "--threshold", "-10.5"]
    assert cli.morse_argv(["morse", "--", "-.."]) == ["morse", "--", "-.."]


def test_no_numpy_subprocess(tmp_path: Path) -> None:
    """Answer QX06 — SPEC_ADFGVX §2.2, §9.1 step 0, §12.10: with numpy blocked, check and
    morse succeed, encrypt/decrypt succeed (fake kernels, no module imports numpy) and solve
    exits 2 with the message of §2.2 before reading the ciphertext (a missing file: still 2)."""
    cipher = tmp_path / "c.txt"
    cipher.write_text("DXGXFFDG")
    code = (
        "import sys; sys.modules['numpy'] = None\n"
        "from src.adfgvx import cli\n"
        "from tests.adfgvx import fakes\n"
        "cli.KERNEL_FACTORY = fakes.default_fake_kernels\n"
        f"r = [cli.main(['check', {str(cipher)!r}]), cli.main(['morse', 'DXGX']),\n"
        f"     cli.main(['encrypt', '--square', '{SQ}', '--keyword', 'A', 'AB']),\n"
        f"     cli.main(['decrypt', '--square', '{SQ}', '--keyword', 'A', 'ADFG']),\n"
        f"     cli.main(['solve', {str(tmp_path / 'missing.txt')!r}])]\n"
        "print(r)\n")
    proc = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True,
                          text=True, check=False)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines()[-1] == "[0, 0, 0, 0, 2]"
    assert ("Error: solve needs the package numpy (pip install .[adfgvx])"
            in proc.stderr.splitlines())


def test_preflight_names_the_first_missing_kernel(tmp_path: Path, synth_data: Path,
                                                  monkeypatch: pytest.MonkeyPatch,
                                                  capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §9.10, §12.10: all new kernels stubbed → exit 5 naming keyword_positions
    (K21). The real preflight runs on the registry with K21-K41 replaced by stubs."""
    from src.adfgvx import solve as solve_module
    from src.kernels import ADFGVX_KERNELS, KERNELS

    funcs = {r.function: r.resolve() for r in KERNELS}
    funcs |= {r.function: shared_fakes.stub(r.function) for r in ADFGVX_KERNELS}
    monkeypatch.setattr(solve_module, "default_kernel_functions", lambda: funcs)
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.default_fake_kernels)
    monkeypatch.setattr(cli, "REQUIRE_NUMPY", False)
    cipher = tmp_path / "c.txt"
    cipher.write_text(fakes.FAKE_CIPHERTEXT)
    code, _, err = run(capsys, "solve", str(cipher), "--data-dir", str(synth_data), "--out",
                       str(tmp_path / "out"), "--seed", "1", "--workers", "1")
    assert code == 5
    assert "student kernel 'keyword_positions' (K21, src/common/transposition.py)" in err
    assert not (tmp_path / "out").exists()
