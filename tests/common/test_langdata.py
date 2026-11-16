"""CT2 loader: format, LD1-LD11, projection, real files (SPEC §6, §11.7)."""

import gzip
import json
import math
import struct
from pathlib import Path

import pytest

from codetheorie.common import fetch
from codetheorie.common.errors import LanguageDataError
from codetheorie.common.langdata import (
    LANGUAGES,
    ct2_path,
    load_table,
    ngram_index,
    project_az,
    read_ct2,
)
from tests.ct2_synth import AZ, ct2_bytes, uniform_values, write_ct2


def _file(tmp_path: Path, payload: bytes, name: str = "nl-1gram-nocs.gz") -> Path:
    return write_ct2(tmp_path / "ct2" / name, payload)


def _error(path: Path) -> str:
    with pytest.raises(LanguageDataError) as info:
        read_ct2(path)
    assert info.value.exit_code == 4
    return str(info.value)


# ------------------------------------------------------------------ synthetic files

def test_parse_synthetic_ok(tmp_path: Path) -> None:
    raw = read_ct2(_file(tmp_path, ct2_bytes("nl", 1, AZ)))
    assert raw.header.magic == b"CTLS" and raw.header.language == "nl"
    assert raw.header.n == 1 and raw.header.alphabet == AZ
    assert raw.header.header_bytes == 4 + 3 + 4 + 27
    assert len(raw.values) == 26


def test_projection_of_larger_alphabet(tmp_path: Path) -> None:
    alphabet = AZ + "ÄÖÜß"
    path = _file(tmp_path, ct2_bytes("de", 2, alphabet, uniform_values(alphabet, 2)),
                 "de-2gram-nocs.gz")
    table = project_az(read_ct2(path))
    assert len(table.logp) == 26**2
    assert table.mass_az == pytest.approx((26 / 30) ** 2)
    assert math.fsum(map(math.exp, table.logp)) == pytest.approx(1.0, abs=1e-12)
    assert table.logp[ngram_index("AB")] == pytest.approx(-math.log(26**2))


def test_ngram_index() -> None:
    assert ngram_index("A") == 0 and ngram_index("Z") == 25
    assert ngram_index("BA") == 26 and ngram_index("ABCD") == ((0 * 26 + 1) * 26 + 2) * 26 + 3


def test_ld1_missing(tmp_path: Path) -> None:
    msg = _error(tmp_path / "ct2" / "nl-4gram-nocs.gz")
    assert msg.startswith("language data not found: ")
    assert msg.endswith("; run 'python scripts/fetch_language_data.py'")


def test_ld2_not_gzip(tmp_path: Path) -> None:
    path = write_ct2(tmp_path / "ct2" / "nl-1gram-nocs.gz", b"not gzip", compress=False)
    assert "not a valid gzip stream" in _error(path)
    truncated = gzip.compress(ct2_bytes("nl", 1, AZ))[:-10]
    path = write_ct2(tmp_path / "ct2" / "nl-1gram-nocs.gz", truncated, compress=False)
    assert "not a valid gzip stream" in _error(path)


def test_ld3_magic(tmp_path: Path) -> None:
    msg = _error(_file(tmp_path, ct2_bytes("nl", 1, AZ, magic=b"XXXX")))
    assert msg.endswith("magic is b'XXXX', expected b'CTLS'")


def test_ld4_bad_length(tmp_path: Path) -> None:
    payload = b"CTLS" + b"\xff\xff\xff\xff\xff\x01"
    assert "malformed string length at byte 4" in _error(_file(tmp_path, payload))
    payload = b"CTLS" + b"\x7fnl"
    assert "malformed string length at byte 4" in _error(_file(tmp_path, payload))


def test_ld5_not_utf8(tmp_path: Path) -> None:
    msg = _error(_file(tmp_path, ct2_bytes(b"\xff\xfe", 1, AZ)))
    assert msg.endswith("string at byte 4 is not valid UTF-8")


def test_ld6_language_mismatch(tmp_path: Path) -> None:
    msg = _error(_file(tmp_path, ct2_bytes("en", 1, AZ)))
    assert msg.endswith("language 'en' does not match file name 'nl'")


def test_ld7_n(tmp_path: Path) -> None:
    assert _error(_file(tmp_path, ct2_bytes("nl", 2, AZ))).endswith("n = 2, expected 1")
    bad = b"CTLS" + b"\x02nl" + struct.pack("<i", 7)
    assert _error(_file(tmp_path, bad)).endswith("n = 7, expected 1")


def test_ld8_alphabet(tmp_path: Path) -> None:
    dup = "A" + AZ
    msg = _error(_file(tmp_path, ct2_bytes("nl", 1, dup, uniform_values(dup, 1))))
    assert msg.endswith(f"alphabet '{dup}' has duplicate 'A'")
    lacks = AZ.replace("Q", "Ä")
    msg = _error(_file(tmp_path, ct2_bytes("nl", 1, lacks, uniform_values(lacks, 1))))
    assert msg.endswith(f"alphabet '{lacks}' lacks 'Q'")


def test_ld9_table_size(tmp_path: Path) -> None:
    msg = _error(_file(tmp_path, ct2_bytes("nl", 1, AZ, uniform_values(AZ, 1)[:-1])))
    assert msg.endswith("table has 100 bytes, expected 104")


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, 0.5])
def test_ld10_values(tmp_path: Path, bad: float) -> None:
    values = uniform_values(AZ, 1)
    values[3] = bad
    msg = _error(_file(tmp_path, ct2_bytes("nl", 1, AZ, values)))
    assert "at index 3 is not a log-probability" in msg


def test_ld11_mass(tmp_path: Path) -> None:
    msg = _error(_file(tmp_path, ct2_bytes("nl", 1, AZ, uniform_values(AZ, 1, mass=0.5))))
    assert msg.endswith("total probability 0.5000 outside [0.99, 1.01]")


def test_ld11_tolerance_for_5grams_is_wider(tmp_path: Path) -> None:
    """DECISIONS.md D03: n = 5 accepts up to 1.15 (the CT2 5-gram files reach 1.105)."""
    path = _file(tmp_path, ct2_bytes("nl", 1, AZ, uniform_values(AZ, 1, mass=1.05)))
    assert "outside [0.99, 1.01]" in _error(path)
    # A synthetic 5-gram file would need 26**5 floats (47 MB), so the per-n table is checked.
    from codetheorie.common.langdata import MASS_TOLERANCE
    assert MASS_TOLERANCE[5] == (0.99, 1.15) and MASS_TOLERANCE[4] == (0.99, 1.01)


# ------------------------------------------------------------------ fetch idempotency

def test_fetch_is_idempotent_without_network(tmp_path: Path) -> None:
    ct2 = tmp_path / "ct2"
    names = fetch.file_names(["nl"], [1])
    write_ct2(ct2 / names[0], ct2_bytes("nl", 1, AZ))
    meta = {"url": "u", "commit": "abc", "fetched_at": "t",
            "files": {names[0]: fetch.sha256_file(ct2 / names[0])}}
    (ct2 / "SOURCE.json").write_text(json.dumps(meta))

    def no_network(cmd: object) -> str:
        raise AssertionError(f"network/subprocess used: {cmd}")

    logs: list[str] = []
    report = fetch.fetch_ct2(tmp_path, ["nl"], [1], runner=no_network, log=logs.append)
    assert report.skipped and report.commit == "abc"
    assert logs == ["language data up to date (commit abc)"]

    (ct2 / names[0]).write_bytes(b"changed")
    with pytest.raises(AssertionError, match="network/subprocess used"):
        fetch.fetch_ct2(tmp_path, ["nl"], [1], runner=no_network, log=logs.append)


def test_fetch_never_takes_sp_files() -> None:
    names = fetch.file_names(["nl", "de"], [1, 4])
    assert names == ["nl-1gram-nocs.gz", "nl-4gram-nocs.gz", "de-1gram-nocs.gz",
                     "de-4gram-nocs.gz"]
    assert not any("-sp" in n for n in names)


def test_git_missing_is_exit_4(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fetch.shutil, "which", lambda name: None)
    with pytest.raises(LanguageDataError, match="git not found"):
        fetch.default_runner(["git", "--version"])


# ------------------------------------------------------------------------ real files

@pytest.mark.data
def test_real_headers(data_dir: Path) -> None:
    raw = read_ct2(ct2_path(data_dir, "nl", 1))
    assert (raw.header.magic, raw.header.language, raw.header.n) == (b"CTLS", "nl", 1)
    assert raw.header.alphabet == AZ
    assert read_ct2(ct2_path(data_dir, "nl", 4)).header.header_bytes == 38
    assert read_ct2(ct2_path(data_dir, "de", 1)).header.alphabet == AZ + "ÄÖÜß"
    assert read_ct2(ct2_path(data_dir, "es", 1)).header.alphabet == AZ + "Ñ"
    size = len(gzip.decompress(ct2_path(data_dir, "nl", 4).read_bytes()))
    assert size == 1_827_942


@pytest.mark.data
@pytest.mark.parametrize("lang", LANGUAGES)
def test_real_masses(data_dir: Path, lang: str) -> None:
    one = read_ct2(ct2_path(data_dir, lang, 1))
    assert abs(math.fsum(map(math.exp, one.values)) - 1) < 5e-4
    four = read_ct2(ct2_path(data_dir, lang, 4))
    total = math.fsum(map(math.exp, four.values))
    assert 0.9995 <= total <= 1.0035
    # documented as "between -18.5 and -23.2", rounded to 1 decimal (user decision)
    assert -23.25 <= min(four.values) <= -18.45


@pytest.mark.data
@pytest.mark.parametrize("lang", LANGUAGES)
def test_real_projection(data_dir: Path, lang: str) -> None:
    table = load_table(data_dir, lang, 4)
    expected = {"de": (0.971, 0.975), "es": (0.997, 1.001)}.get(lang, (0.997, 1.0035))
    assert expected[0] <= table.mass_az <= expected[1]
    assert abs(math.fsum(map(math.exp, table.logp)) - 1) < 1e-9
    assert len(table.logp) == 26**4 and table.n == 4 and table.language == lang
    assert load_table(data_dir, lang, 4) is table  # cached


@pytest.mark.data
@pytest.mark.parametrize("lang", LANGUAGES)
def test_real_5gram_files_pass_the_per_n_tolerance(data_dir: Path, lang: str) -> None:
    path = ct2_path(data_dir, lang, 5)
    if not path.is_file():
        pytest.skip("5-gram file not fetched")
    raw = read_ct2(path)
    assert 0.99 <= math.fsum(map(math.exp, raw.values)) <= 1.15
