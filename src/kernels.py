"""Registry of the student kernels K01-K42 (SPEC.md §1, SPEC_ADFGVX.md §1, §3.3).

Used by the preflights (SPEC §8.7, SPEC_ADFGVX §9.10) and by the guard test (SPEC §11.12,
D10, D16). ``KERNELS`` is exactly K01-K20 (Opgave 2, unchanged); ``ADFGVX_KERNELS`` is
K21-K42 (Opgave 3). The order is the recommended implementation order, except K42 (added by
decision S05), which comes before the new K37 and K41 that use it (SPEC_ADFGVX §1, D36).
"""

import importlib
from collections.abc import Callable
from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class KernelRef:
    id: str
    module: str
    function: str

    def resolve(self) -> Callable[..., object]:
        func: Callable[..., object] = getattr(importlib.import_module(self.module), self.function)
        return func

    @property
    def path(self) -> str:
        return self.module.replace(".", "/") + ".py"


KERNELS: Final[tuple[KernelRef, ...]] = (
    KernelRef("K01", "src.playfair.square", "square_from_keyword"),
    KernelRef("K02", "src.playfair.square", "letter_positions"),
    KernelRef("K03", "src.playfair.prepare", "prepare_plaintext"),
    KernelRef("K04", "src.playfair.cipher", "encrypt_digraph"),
    KernelRef("K05", "src.playfair.cipher", "decrypt_digraph"),
    KernelRef("K06", "src.playfair.cipher", "encrypt_prepared"),
    KernelRef("K07", "src.playfair.cipher", "decrypt_text"),
    KernelRef("K08", "src.common.scoring", "ngram_score"),
    KernelRef("K09", "src.common.scoring", "average_ngram_score"),
    KernelRef("K10", "src.common.scoring", "choose_language"),
    KernelRef("K11", "src.common.scoring", "rank_languages"),
    KernelRef("K12", "src.playfair.mutations", "swap_letters"),
    KernelRef("K13", "src.playfair.mutations", "swap_rows"),
    KernelRef("K14", "src.playfair.mutations", "swap_columns"),
    KernelRef("K15", "src.playfair.mutations", "mutate_key"),
    KernelRef("K16", "src.common.annealing", "accept"),
    KernelRef("K17", "src.common.annealing", "linear_schedule"),
    KernelRef("K18", "src.common.annealing", "anneal"),
    KernelRef("K19", "src.playfair.attack", "search_one"),
    KernelRef("K20", "src.playfair.prepare", "clean_plaintext"),
)

ADFGVX_KERNELS: Final[tuple[KernelRef, ...]] = (
    KernelRef("K21", "src.common.transposition", "keyword_positions"),
    KernelRef("K22", "src.common.transposition", "column_lengths"),
    KernelRef("K23", "src.common.transposition", "transpose"),
    KernelRef("K24", "src.common.transposition", "untranspose"),
    KernelRef("K25", "src.adfgvx.square", "polybius_encode"),
    KernelRef("K26", "src.adfgvx.square", "polybius_decode"),
    KernelRef("K27", "src.adfgvx.phase1", "digram_ioc"),
    KernelRef("K28", "src.adfgvx.phase1", "digram_pair_ioc"),
    KernelRef("K29", "src.adfgvx.phase1", "transposition_score"),
    KernelRef("K30", "src.common.order_search", "swap_two_columns"),
    KernelRef("K31", "src.common.order_search", "move_one_column"),
    KernelRef("K32", "src.common.order_search", "swap_column_blocks"),
    KernelRef("K33", "src.common.order_search", "move_column_block"),
    KernelRef("K34", "src.common.order_search", "order_neighbours"),
    KernelRef("K35", "src.common.order_search", "climb_order"),
    KernelRef("K36", "src.adfgvx.phase2", "swap_symbols"),
    KernelRef("K37", "src.adfgvx.phase2", "mutate_substitution"),
    KernelRef("K38", "src.adfgvx.phase2", "frequency_rank_key"),
    KernelRef("K39", "src.adfgvx.phase2", "symbol_score"),
    KernelRef("K40", "src.adfgvx.phase2", "symbol_average_score"),
    KernelRef("K41", "src.adfgvx.phase2", "search_substitution"),
    KernelRef("K42", "src.adfgvx.phase2", "letter_digrams"),  # decision S05
)

ALL_KERNELS: Final[tuple[KernelRef, ...]] = KERNELS + ADFGVX_KERNELS

BY_NAME: Final[dict[str, KernelRef]] = {k.function: k for k in ALL_KERNELS}
STUB_PREFIX: Final[str] = "student kernel:"


def kernel_for_stub(exc: BaseException) -> KernelRef | None:
    """The kernel a stub's NotImplementedError refers to, or None for any other exception."""
    if not isinstance(exc, NotImplementedError):
        return None
    message = str(exc)
    if not message.startswith(STUB_PREFIX):
        return None
    return BY_NAME.get(message.removeprefix(STUB_PREFIX).strip())
