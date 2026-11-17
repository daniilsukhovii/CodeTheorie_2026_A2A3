"""Bundle of the kernels that the orchestration calls (SPEC.md §4.6, D12).

``solve.py``, ``check.py`` and ``cli.py`` call kernels only through this bundle, so that
non-kernel tests can inject fakes (module-level, picklable functions). Fakes must not
implement Playfair or n-gram scoring (CLAUDE.md).
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Self

from codetheorie.common.annealing import AnnealResult
from codetheorie.common.langdata import NGramTable


@dataclass(frozen=True, slots=True)
class PlayfairKernels:
    square_from_keyword: Callable[[str], str]
    letter_positions: Callable[[str], dict[str, tuple[int, int]]]
    prepare_plaintext: Callable[[str, str], str]  # (letters, filler) (SPEC §4.6, change 02b)
    encrypt_prepared: Callable[..., str]
    decrypt_text: Callable[..., str]
    ngram_score: Callable[[str, NGramTable], float]
    average_ngram_score: Callable[[str, NGramTable], float]
    choose_language: Callable[[Mapping[str, float]], list[str]]
    search_one: Callable[..., AnnealResult[str]]
    clean_plaintext: Callable[[str, str], str]  # (prepared, filler) (SPEC §4.6, change 02b)

    @classmethod
    def default(cls) -> Self:
        """The real student kernels."""
        from codetheorie.common import scoring
        from codetheorie.playfair import attack, cipher, prepare, square

        return cls(
            square_from_keyword=square.square_from_keyword,
            letter_positions=square.letter_positions,
            prepare_plaintext=prepare.prepare_plaintext,
            encrypt_prepared=cipher.encrypt_prepared,
            decrypt_text=cipher.decrypt_text,
            ngram_score=scoring.ngram_score,
            average_ngram_score=scoring.average_ngram_score,
            choose_language=scoring.choose_language,
            search_one=attack.search_one,
            clean_plaintext=prepare.clean_plaintext,
        )
