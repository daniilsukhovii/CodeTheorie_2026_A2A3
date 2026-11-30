"""Fake kernels and workers for infrastructure tests (SPEC.md §4.6, D12).

Module-level and picklable. They do NOT implement any student kernel (CLAUDE.md): no
Playfair, no n-gram scoring, no language choice, no annealing. Each fake returns a
constant, echoes its input (possibly tagged with an argument it received), looks a value
up in a fixed table of this module or of the test (FAKE_SCORES, LANGUAGE_OFFSET,
FAKE_LANGUAGE_ORDER), or raises a fixed exception. ``fake_ngram_score`` multiplies the
looked-up value by the text length minus 3, so that sum and average stay consistent.
"""

import functools
import os
import random
import signal
import time
from collections.abc import Callable, Mapping, Sequence

from src.common.annealing import AnnealResult, StepInfo
from src.common.langdata import NGramTable
from src.playfair.kernels import PlayfairKernels

CONSTANT_KEY = "PALMERSTONBCDFGHIKQUVWXYZ"

# Keys returned by fake_search_one, by restart number, and the "score" of each key.
FAKE_KEYS = (
    "ZYXWVUTSRQPONMLKIHGFEDCBA",  # restart 0
    "BACDEFGHIKLMNOPQRSTUVWXYZ",  # restart 1
    "ABCDEFGHIKLMNOPQRSTUVWXYZ",  # restart 2
)
FAKE_SCORES = {FAKE_KEYS[0]: -9.30, FAKE_KEYS[1]: -9.32, FAKE_KEYS[2]: -9.34}
LANGUAGE_OFFSET = {"en": 0.0, "de": -0.5, "nl": -3.0, "fr": -3.0, "es": -3.0, "it": -3.0}
FAKE_LANGUAGE_ORDER: tuple[str, ...] = ("en", "de", "es", "fr", "it", "nl")
"""Default language order of fake_choose_language; a test may pass another order to
fake_kernels(). It is a fixed table, not computed from the scores."""


def fake_square_from_keyword(keyword: str) -> str:
    return CONSTANT_KEY


def fake_letter_positions(key: str) -> dict[str, tuple[int, int]]:
    return {}


def identity(text: str) -> str:
    return text


def fake_prepare_plaintext(letters: str, filler: str = "X") -> str:
    """Echo of the input; accepts the filler argument (change 02b). Not a preparation."""
    return letters


def filler_echo_prepare(letters: str, filler: str = "X") -> str:
    """Echo of the input followed by the filler letter it received, so a test can see which
    filler the CLI passed to K03 (SPEC §10.1, change 02b). Not a preparation."""
    return letters + filler


FAKE_CIPHERTEXT = "AB" * 350
"""The synthetic ciphertext used with these fakes (not a Playfair ciphertext)."""


def fake_encrypt_prepared(square: object, prepared: str, variant: object = None) -> str:
    """Inverse of fake_decrypt_text for FAKE_CIPHERTEXT: put its first 25 letters back
    (shorter texts are echoed)."""
    if len(prepared) < 25:
        return prepared
    return FAKE_CIPHERTEXT[:25] + prepared[25:]


def fake_decrypt_text(square: object, ciphertext: str, variant: object = None) -> str:
    """Echo the key in front of the ciphertext so that the fake score can see it."""
    key = getattr(square, "key", "")
    return key + ciphertext[len(key):] if len(ciphertext) >= len(key) else ciphertext


def fake_ngram_score(text: str, table: NGramTable) -> float:
    return fake_average_ngram_score(text, table) * max(1, len(text) - table.n + 1)


def fake_average_ngram_score(text: str, table: NGramTable) -> float:
    """Look the (echoed) key up in FAKE_SCORES; shift by a per-language offset."""
    return FAKE_SCORES.get(text[:25], -15.0) + LANGUAGE_OFFSET.get(table.language, -3.0)


def fake_choose_language(scores: Mapping[str, float],
                         order: Sequence[str] = FAKE_LANGUAGE_ORDER) -> list[str]:
    """The fixed ``order`` supplied by the test, filtered to the keys of ``scores``. The
    score values are ignored, so this is not K10."""
    missing = set(scores) - set(order)
    if missing:
        raise ValueError(f"fake language order lacks {sorted(missing)}")
    return [lang for lang in order if lang in scores]


def fake_search_one(ciphertext: str, table: NGramTable, initial_key: str, rng: random.Random,
                    params: object, on_step: object = None) -> AnnealResult[str]:
    """Return a fixed key per restart: the restart number is not known here, so the
    initial key's first letter selects it deterministically."""
    key = FAKE_KEYS[ord(initial_key[0]) % len(FAKE_KEYS)]
    if callable(on_step):  # one fixed step report, so that -v has something to print
        on_step(StepInfo(0, float(getattr(params, "t0", 0.0)), -1.0, -1.0, 3, 1))
    return AnnealResult(key, -1.0, key, -1.0, 3, 1, 1)


def interrupting_search_one(ciphertext: str, table: NGramTable, initial_key: str,
                            rng: random.Random, params: object,
                            on_step: object = None) -> AnnealResult[str]:
    """Like fake_search_one, but a run in language ``de`` raises KeyboardInterrupt (a
    Ctrl-C during that run; workers = 1)."""
    if table.language == "de":
        raise KeyboardInterrupt
    return fake_search_one(ciphertext, table, initial_key, rng, params, on_step)


def failing_search_one(ciphertext: str, table: NGramTable, initial_key: str,
                       rng: random.Random, params: object,
                       on_step: object = None) -> AnnealResult[str]:
    """Like fake_search_one, but every run in language ``de`` fails with RuntimeError."""
    if table.language == "de":
        raise RuntimeError("fake failure")
    return fake_search_one(ciphertext, table, initial_key, rng, params, on_step)


def messageless_value_error(*args: object) -> str:
    """An encrypt_prepared that rejects every plaintext with a ValueError without message."""
    raise ValueError


def fake_clean_plaintext(prepared: str, filler: str = "X") -> str:
    """Lower-case echo tagged with the filler letter it received (change 02b)."""
    return f"{prepared.lower()}<{filler}>"


def fake_kernels(language_order: Sequence[str] = FAKE_LANGUAGE_ORDER) -> PlayfairKernels:
    """The bundle of fakes; ``language_order`` is what fake_choose_language returns."""
    choose: Callable[[Mapping[str, float]], list[str]] = functools.partial(
        fake_choose_language, order=tuple(language_order))
    return PlayfairKernels(
        square_from_keyword=fake_square_from_keyword,
        letter_positions=fake_letter_positions,
        prepare_plaintext=fake_prepare_plaintext,
        encrypt_prepared=fake_encrypt_prepared,
        decrypt_text=fake_decrypt_text,
        ngram_score=fake_ngram_score,
        average_ngram_score=fake_average_ngram_score,
        choose_language=choose,
        search_one=fake_search_one,
        clean_plaintext=fake_clean_plaintext,
    )


def stub(name: str) -> object:
    """A callable that behaves like an unfilled student-kernel stub named ``name``."""

    def _stub(*args: object, **kwargs: object) -> object:
        raise NotImplementedError("student kernel: " + name)

    return _stub


# ----------------------------------------------------------- run_rounds fake workers

def outcome_worker(payload: tuple[str, int, bool, float]) -> tuple[str, int, bool]:
    """payload = (group, round, success, sleep seconds); returns (group, round, success)."""
    group, rnd, success, sleep = payload
    if sleep:
        time.sleep(sleep)
    return group, rnd, success


def failing_worker(payload: tuple[str, int, bool, float]) -> tuple[str, int, bool]:
    if payload[1] == 0 and payload[0] == "b":
        raise RuntimeError("boom")
    return outcome_worker(payload)


def is_success(result: tuple[str, int, bool]) -> bool:
    return result[2]


def reraise_stub_exit(code: int, err: str) -> None:
    """Kernel CLI tests: turn exit 5 (SPEC §8.7) back into the stub's NotImplementedError,
    so that ``pytest -m kernel`` fails only with NotImplementedError while kernels are
    missing."""
    import re

    if code == 5:
        m = re.search(r"student kernel '(\w+)'", err)
        raise NotImplementedError("student kernel: " + (m.group(1) if m else "?"))


# ------------------------------------------------- Ctrl-C fakes (SPEC §8.4, change 05)

_MARKER = ""


def set_marker(value: str) -> None:
    """A pool initializer that leaves a trace the worker can report."""
    global _MARKER
    _MARKER = value


def sigint_report_worker(payload: object) -> tuple[bool, str]:
    """(SIGINT is ignored in this worker, the value set by set_marker)."""
    return signal.getsignal(signal.SIGINT) is signal.SIG_IGN, _MARKER


def ctrl_c_worker(payload: tuple[str, int, int, str]) -> tuple[str, int, bool]:
    """payload = (group, round, main pid, action). action "" returns at once; "interrupt"
    waits 1 s, sends SIGINT to the main process (a Ctrl-C) and then sleeps; "interrupt-die"
    sends it and then exits the worker abruptly; "die" exits abruptly without SIGINT."""
    group, rnd, main_pid, action = payload
    if action:
        time.sleep(1.0)
        if action.startswith("interrupt"):
            os.kill(main_pid, signal.SIGINT)
        if action.endswith("die"):
            os._exit(1)
        time.sleep(30)
    return group, rnd, False
