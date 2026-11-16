"""Exception hierarchy with exit codes (SPEC.md §3.2, §10.3).

``str(error)`` is the message printed after ``"Error: "``.
"""

from typing import ClassVar


class CodetheorieError(Exception):
    """Base class; unexpected internal errors use exit code 10."""

    exit_code: ClassVar[int] = 10


class UsageError(CodetheorieError):
    """Bad option combination, invalid parameter value, non-empty --out."""

    exit_code = 2


class InputError(CodetheorieError):
    """Invalid plaintext, ciphertext, key, or unreadable input file."""

    exit_code = 3


class LanguageDataError(CodetheorieError):
    """Missing or malformed CT2 language data (LD1-LD11), or git missing for fetch."""

    exit_code = 4


class KernelNotImplemented(CodetheorieError):
    """A student kernel still raises its NotImplementedError stub (SPEC.md §8.7)."""

    exit_code = 5

    def __init__(self, kernel_id: str, name: str, module: str) -> None:
        self.kernel_id = kernel_id
        self.name = name
        self.module = module
        path = "codetheorie/" + module.removeprefix("codetheorie.").replace(".", "/") + ".py"
        super().__init__(
            f"student kernel '{name}' ({kernel_id}, {path}) is not implemented yet"
        )


class VerificationFailed(CodetheorieError):
    """``check``: the re-encryption does not give the ciphertext back."""

    exit_code = 1
