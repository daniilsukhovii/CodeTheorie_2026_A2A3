"""Infrastructure: alphabet, text normalisation, seeds, results, CLI helpers (SPEC §3, §11.12)."""

import argparse
import json
import math
from pathlib import Path

import pytest

from codetheorie.common.alphabet import AZ, PLAYFAIR25, from_indices, to_indices
from codetheorie.common.cli_common import parse_languages, read_text_file, run_main
from codetheorie.common.errors import InputError, KernelNotImplemented, UsageError
from codetheorie.common.results import format_cell, prepare_out_dir, write_csv, write_json
from codetheorie.common.rng import derive_seed, make_rng, resolve_master_seed
from codetheorie.common.text import find_foreign, strip_and_upper


def test_alphabets() -> None:
    assert len(AZ) == 26 and len(PLAYFAIR25) == 25 and "J" not in PLAYFAIR25
    assert to_indices("AZ") == bytes([0, 25])
    assert from_indices(to_indices("HELLO")) == "HELLO"
    with pytest.raises(ValueError):
        to_indices("J", PLAYFAIR25)


def test_strip_and_upper_removes_all_whitespace_and_uppercases() -> None:
    n = strip_and_upper("ab c\td\nE", AZ, error_message="bad")
    assert n.text == "ABCDE" and n.removed_whitespace == 3 and n.lowercased == 4


@pytest.mark.parametrize("raw", ["é", "Ä", "ß", "ñ", "1", "!", "'"])
def test_strip_and_upper_rejects_foreign(raw: str) -> None:
    with pytest.raises(InputError, match=r"^bad$"):
        strip_and_upper("AB" + raw, AZ, error_message="bad")


def test_find_foreign() -> None:
    assert find_foreign("ab 1c!", AZ) == [(3, "1"), (5, "!")]


def test_derive_seed_stable_and_order_sensitive() -> None:
    assert derive_seed(1, "playfair", "en", 0) == 13767587165572965009
    assert derive_seed(2026, "fixture", "nl") == 12342949470263170741
    assert derive_seed(0) == 1541725285154947874
    assert derive_seed(1, "en", "playfair", 0) != derive_seed(1, "playfair", "en", 0)
    assert make_rng(5).random() == make_rng(5).random()


def test_resolve_master_seed() -> None:
    assert resolve_master_seed(7) == (7, False)
    seed, generated = resolve_master_seed(None)
    assert generated and 0 <= seed < 2**32


def test_parse_languages() -> None:
    assert parse_languages("EN, de,en") == ("en", "de")
    with pytest.raises(argparse.ArgumentTypeError):
        parse_languages("xx")


def test_read_text_file_utf8_error(tmp_path: Path) -> None:
    p = tmp_path / "bad.txt"
    p.write_bytes(b"\xff\xfe")
    with pytest.raises(InputError, match="is not valid UTF-8"):
        read_text_file(p)
    with pytest.raises(InputError, match="cannot read"):
        read_text_file(tmp_path / "missing.txt")


def test_prepare_out_dir(tmp_path: Path) -> None:
    out = tmp_path / "o"
    assert prepare_out_dir(out, prefix="x", force=False) == out
    (out / "f").write_text("x")
    with pytest.raises(UsageError, match="not empty"):
        prepare_out_dir(out, prefix="x", force=False)
    assert prepare_out_dir(out, prefix="x", force=True) == out
    auto = prepare_out_dir(None, prefix="playfair", force=False, root=tmp_path / "r")
    assert auto.is_dir() and auto.name.startswith("playfair-")


def test_writers(tmp_path: Path) -> None:
    write_json(tmp_path / "a.json", {"b": 1, "a": [1.5]})
    text = (tmp_path / "a.json").read_text()
    assert text.endswith("\n") and list(json.loads(text)) == ["b", "a"]
    write_csv(tmp_path / "r.csv", ["x", "y", "z"], [[1.0, True, None]])
    assert (tmp_path / "r.csv").read_text() == "x,y,z\n1.000000,true,\n"
    assert format_cell(math.nan) == "nan"


def test_run_main_maps_exit_codes() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true")

    def raises(exc: BaseException) -> int:
        raise exc

    assert run_main(lambda a: raises(InputError("x")), parser, []) == 3
    assert run_main(lambda a: raises(KernelNotImplemented("K01", "f", "m")), parser, []) == 5
    assert run_main(lambda a: raises(KeyboardInterrupt()), parser, []) == 130
    assert run_main(lambda a: raises(RuntimeError("x")), parser, []) == 10
    assert run_main(lambda a: 0, parser, ["--bogus"]) == 2


def test_kernel_not_implemented_message() -> None:
    exc = KernelNotImplemented("K01", "square_from_keyword", "codetheorie.playfair.square")
    assert str(exc) == ("student kernel 'square_from_keyword' (K01, "
                        "codetheorie/playfair/square.py) is not implemented yet")
