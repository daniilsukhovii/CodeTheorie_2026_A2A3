"""Bundle of the kernels that the ADFGVX orchestration calls (SPEC_ADFGVX.md §4.7, D31).

``solve.py``, ``check.py`` and ``cli.py`` call kernels only through this bundle, so that
non-kernel tests can inject fakes (module-level, picklable functions). Fakes must not
implement a substitution, a transposition, a statistic or a search (CLAUDE.md).
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Self

from src.common.annealing import AnnealResult
from src.common.langdata import NGramTable
from src.common.order_search import ClimbResult
from src.common.transposition import Positions


@dataclass(frozen=True, slots=True)
class AdfgvxKernels:
    keyword_positions: Callable[[str], Positions]
    transpose: Callable[[str, Sequence[int]], str]
    untranspose: Callable[[str, Sequence[int]], str]
    polybius_encode: Callable[[str, str], str]
    polybius_decode: Callable[[str, str], str]
    transposition_score: Callable[[str, Positions, float], float]
    climb_order: Callable[..., ClimbResult]
    frequency_rank_key: Callable[[str, NGramTable], str]
    symbol_score: Callable[[str, NGramTable, float], float]
    symbol_average_score: Callable[[str, NGramTable, float], float]
    search_substitution: Callable[..., AnnealResult[str]]
    choose_language: Callable[[Mapping[str, float]], list[str]]

    @classmethod
    def default(cls) -> Self:
        """The real student kernels."""
        from src.adfgvx import phase1, phase2, square
        from src.common import order_search, scoring, transposition

        return cls(
            keyword_positions=transposition.keyword_positions,
            transpose=transposition.transpose,
            untranspose=transposition.untranspose,
            polybius_encode=square.polybius_encode,
            polybius_decode=square.polybius_decode,
            transposition_score=phase1.transposition_score,
            climb_order=order_search.climb_order,
            frequency_rank_key=phase2.frequency_rank_key,
            symbol_score=phase2.symbol_score,
            symbol_average_score=phase2.symbol_average_score,
            search_substitution=phase2.search_substitution,
            choose_language=scoring.choose_language,
        )
