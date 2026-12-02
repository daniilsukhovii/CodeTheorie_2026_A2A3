"""Guard for the student-kernel boundary (CLAUDE.md, SPEC §1, §11.12, D10;
SPEC_ADFGVX §3.3, D16).

Holds BEFORE and AFTER the student fills a kernel: it checks the markers, docstrings and
where stub errors may occur — never that a body is still the stub.
"""

import ast
import inspect
from pathlib import Path

import pytest

from src.kernels import ADFGVX_KERNELS, ALL_KERNELS, KERNELS

PACKAGE = Path(__file__).resolve().parents[1] / "src"
STUB_TEXT = 'NotImplementedError("student kernel:'


def _functions(tree: ast.AST) -> list[ast.FunctionDef]:
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]


def test_registry_is_k01_to_k20() -> None:
    assert [k.id for k in KERNELS] == [f"K{i:02d}" for i in range(1, 21)]
    assert len({(k.module, k.function) for k in KERNELS}) == 20


def test_adfgvx_registry_is_k21_to_k42() -> None:
    """SPEC_ADFGVX §3.3 (D16); K42 added by decision S05 (D36)."""
    assert [k.id for k in ADFGVX_KERNELS] == [f"K{i:02d}" for i in range(21, 43)]
    assert len({(k.module, k.function) for k in ADFGVX_KERNELS}) == 22
    names = [k.function for k in ALL_KERNELS]
    assert len(names) == len(set(names)) == 42
    assert ALL_KERNELS == KERNELS + ADFGVX_KERNELS


def _pseudocode(doc: str) -> str:
    """The text of the Pseudocode section: from its heading to the next section heading."""
    lines = doc.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().startswith("Pseudocode"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("Hints"))
    return inspect.cleandoc("\n".join(lines[start + 1:end]))


@pytest.mark.parametrize("ref", ALL_KERNELS, ids=lambda r: f"{r.id}-{r.function}")
def test_kernel_marker_and_docstring(ref: object) -> None:
    func = ref.resolve()  # type: ignore[attr-defined]
    _lines, start = inspect.getsourcelines(func)
    source = Path(inspect.getsourcefile(func) or "").read_text(encoding="utf-8").splitlines()
    assert source[start - 2].strip() == "# STUDENT KERNEL", ref
    doc = inspect.getdoc(func) or ""
    assert doc.startswith(ref.id)  # type: ignore[attr-defined]
    for section in ("Contract", "Pseudocode", "Hints", "Complexity", "References"):
        assert section in doc, (ref, section)
    if ref in KERNELS:
        assert "SPEC.md" in doc
        return
    # K21-K42 (SPEC_ADFGVX §3.3, D16)
    assert "SPEC_ADFGVX.md" in doc
    assert "Invariants" in doc, ref
    pseudocode = _pseudocode(doc)
    assert pseudocode.strip(), ref
    with pytest.raises(SyntaxError):  # CLAUDE.md: pseudocode must not be valid Python
        ast.parse(pseudocode)


def test_stub_errors_only_inside_registered_kernels() -> None:
    registered = {(k.module, k.function) for k in ALL_KERNELS}
    for path in PACKAGE.rglob("*.py"):
        module = ".".join(path.relative_to(PACKAGE.parent).with_suffix("").parts)
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        for func in _functions(tree):
            raises_nie = [n for n in ast.walk(func) if isinstance(n, ast.Raise)
                          and n.exc is not None and "NotImplementedError" in ast.unparse(n.exc)]
            if not raises_nie:
                continue
            assert (module, func.name) in registered, f"{module}.{func.name} raises NIE"
            body = func.body[1:] if ast.get_docstring(func) is not None else func.body
            stub = [n for n in raises_nie if STUB_TEXT in ast.unparse(n).replace("'", '"')]
            if stub:
                assert len(body) == 1 and body[0] is stub[0], f"{module}.{func.name}"
                assert ast.unparse(stub[0].exc) == (
                    f"NotImplementedError('student kernel: {func.name}')")
        # the stub text must not appear anywhere else (e.g. in docstrings or helpers)
        occurrences = text.count(STUB_TEXT)
        in_kernels = sum(1 for f in _functions(tree)
                         if (module, f.name) in registered
                         and STUB_TEXT in (ast.get_source_segment(text, f) or ""))
        assert occurrences == in_kernels, path
