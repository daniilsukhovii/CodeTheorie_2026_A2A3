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
    KernelRef("K01", "codetheorie.playfair.square", "square_from_keyword"),
    KernelRef("K02", "codetheorie.playfair.square", "letter_positions"),
    KernelRef("K03", "codetheorie.playfair.prepare", "prepare_plaintext"),
    KernelRef("K04", "codetheorie.playfair.cipher", "encrypt_digraph"),
    KernelRef("K05", "codetheorie.playfair.cipher", "decrypt_digraph"),
    KernelRef("K06", "codetheorie.playfair.cipher", "encrypt_prepared"),
    KernelRef("K07", "codetheorie.playfair.cipher", "decrypt_text"),
    KernelRef("K08", "codetheorie.common.scoring", "ngram_score"),
    KernelRef("K09", "codetheorie.common.scoring", "average_ngram_score"),
    KernelRef("K10", "codetheorie.common.scoring", "choose_language"),
    KernelRef("K11", "codetheorie.common.scoring", "rank_languages"),
    KernelRef("K12", "codetheorie.playfair.mutations", "swap_letters"),
    KernelRef("K13", "codetheorie.playfair.mutations", "swap_rows"),
    KernelRef("K14", "codetheorie.playfair.mutations", "swap_columns"),
    KernelRef("K15", "codetheorie.playfair.mutations", "mutate_key"),
    KernelRef("K16", "codetheorie.common.annealing", "accept"),
    KernelRef("K17", "codetheorie.common.annealing", "linear_schedule"),
    KernelRef("K18", "codetheorie.common.annealing", "anneal"),
    KernelRef("K19", "codetheorie.playfair.attack", "search_one"),
    KernelRef("K20", "codetheorie.playfair.prepare", "clean_plaintext"),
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
