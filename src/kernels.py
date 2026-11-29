"""Registry of the student kernels K01-K20 (SPEC.md §1).

Used by the preflight (SPEC §8.7) and by the guard test (SPEC §11.12, D10). The order is
the recommended implementation order.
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

BY_NAME: Final[dict[str, KernelRef]] = {k.function: k for k in KERNELS}
STUB_PREFIX: Final[str] = "student kernel:"


def kernel_for_stub(exc: BaseException) -> KernelRef | None:
    """The kernel a stub's NotImplementedError refers to, or None for any other exception."""
    if not isinstance(exc, NotImplementedError):
        return None
    message = str(exc)
    if not message.startswith(STUB_PREFIX):
        return None
    return BY_NAME.get(message.removeprefix(STUB_PREFIX).strip())
