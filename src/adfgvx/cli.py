"""Command line: ``python -m src.adfgvx encrypt|decrypt|solve|check|morse`` (SPEC_ADFGVX.md §11).

Conventions as SPEC.md §3.10 (D02): results on stdout; progress, warnings and errors on
stderr; exit codes of SPEC_ADFGVX §11.3. Every input error is detected before any warning
is printed (D21).
"""

import argparse
import json
import re
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from src.adfgvx import config
from src.adfgvx.check import (
    ciphertext_facts,
    format_facts,
    validate_ciphertext,
    verify_reencryption,
)
from src.adfgvx.cipher import decrypt_parts, encrypt_parts, normalise_plaintext
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.keys import TranspositionKey, normalise_keyword, parse_order
from src.adfgvx.morse import InputFormat, encode_morse
from src.adfgvx.phase1 import Phase1Params
from src.adfgvx.phase2 import Phase2Params
from src.adfgvx.solve import SolveConfig, preflight, solve
from src.adfgvx.square import NormalisedSquare, format_square, normalise_square
from src.common.cli_common import (
    EXIT_INTERRUPTED,
    add_common_options,
    default_workers,
    positive_int,
    read_text_file,
    run_main,
)
from src.common.errors import InputError, KernelNotImplemented, UsageError, VerificationFailed
from src.common.langdata import NGramTable
from src.common.progress import Progress
from src.common.results import prepare_out_dir
from src.common.rng import resolve_master_seed
from src.common.transposition import MAX_KEY_LENGTH, is_positions
from src.kernels import kernel_for_stub

NUMPY_ERROR = "solve needs the package numpy (pip install .[adfgvx])"
WORDNINJA_ERROR = "--split-words needs the package wordninja (pip install wordninja)"
_MORSE_ARG = re.compile(r"[.\-/\s]+")

# Kernels used by the commands; tests may replace this with a bundle of fakes (and then
# switch off the preflight, which always checks the real kernels of the registry, and the
# numpy check, which orchestration tests with fakes do not need, D30).
KERNEL_FACTORY: Callable[[], AdfgvxKernels] = AdfgvxKernels.default
PREFLIGHT: Callable[[NGramTable, NGramTable], None] | None = preflight
REQUIRE_NUMPY: bool = True


def _kernels() -> AdfgvxKernels:
    return KERNEL_FACTORY()


# --------------------------------------------------------------------------- helpers

def check_dependencies(split_words: bool) -> None:
    """§9.1 step 0 (answer QX06): numpy for solve, wordninja for --split-words; exit 2."""
    if REQUIRE_NUMPY:
        try:
            import numpy  # noqa: F401 - availability check only
        except ImportError:
            raise UsageError(NUMPY_ERROR) from None
    if split_words:
        try:
            import wordninja  # noqa: F401 - availability check only
        except ImportError:
            raise UsageError(WORDNINJA_ERROR) from None


def read_input(args: argparse.Namespace) -> str:
    if args.text is not None and args.input is not None:
        raise UsageError("give either TEXT or -i FILE, not both")
    if args.text is not None:
        return str(args.text)
    if args.input is not None:
        return read_text_file(args.input)
    data = sys.stdin.buffer.read()
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError("<stdin> is not valid UTF-8") from None


def write_output(args: argparse.Namespace, lines: Sequence[str]) -> None:
    text = "\n".join(lines) + "\n"
    if args.output is not None:
        args.output.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def resolve_key(args: argparse.Namespace, kernels: AdfgvxKernels) -> TranspositionKey:
    """--keyword (§10.3 steps 1-6, then K21) or --order (D23)."""
    if args.keyword is not None:
        word, warnings = normalise_keyword(args.keyword)
        return TranspositionKey(tuple(kernels.keyword_positions(word)), word, warnings)
    return parse_order(args.order)


def _warn_all(progress: Progress, *groups: Sequence[str]) -> None:
    for group in groups:
        for w in group:
            progress.warn(w)


def _show_key(square: NormalisedSquare, key: TranspositionKey, progress: Progress) -> None:
    progress.info(f"positions: {' '.join(map(str, key.positions))}")
    progress.info(f"square: {square.square}")
    for row in format_square(square.square):
        progress.info(f"  {row}")


# --------------------------------------------------------------------------- commands

def cmd_encrypt(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    plaintext = normalise_plaintext(read_input(args)).text  # input errors first (D21)
    square = normalise_square(args.square)
    kernels = _kernels()
    key = resolve_key(args, kernels)
    _warn_all(progress, square.warnings, key.warnings)
    intermediate, ciphertext = encrypt_parts(plaintext, square.square, key.positions, kernels)
    if args.verbose:
        _show_key(square, key, progress)
        progress.info(f"intermediate: {intermediate}")
    write_output(args, [ciphertext])
    return 0


def cmd_decrypt(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    ciphertext = validate_ciphertext(read_input(args))  # input errors first (D21)
    square = normalise_square(args.square)
    kernels = _kernels()
    key = resolve_key(args, kernels)
    _warn_all(progress, ciphertext.warnings, square.warnings, key.warnings)
    intermediate, plaintext = decrypt_parts(ciphertext.text, square.square, key.positions,
                                            kernels)
    if args.verbose:
        _show_key(square, key, progress)
        progress.info(f"intermediate: {intermediate}")
    write_output(args, [plaintext])
    return 0


def cmd_solve(args: argparse.Namespace) -> int:
    from src.adfgvx.output import format_summary, write_solve_outputs

    check_dependencies(args.split_words)  # step 0, before any work (answer QX06)
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    seed, generated = resolve_master_seed(args.seed)
    created = args.out is None or not args.out.exists()
    out_dir = prepare_out_dir(args.out, prefix="adfgvx", force=args.force)
    cfg = SolveConfig(
        ciphertext_path=args.ciphertext_file, languages=tuple(args.languages),
        phase1=Phase1Params(key_lengths=args.key_lengths, restarts=args.restarts,
                            pair_weight=args.pair_weight),
        candidates=args.candidates,
        phase2=Phase2Params(t0=args.t0, t_step=args.t_step,
                            iterations_per_step=args.iterations_per_step,
                            digit_penalty=args.digit_penalty),
        max_runs=args.max_runs, threshold=args.threshold, seed=seed, seed_generated=generated,
        workers=args.workers if args.workers is not None else default_workers(),
        data_dir=args.data_dir, out_dir=out_dir, split_words=args.split_words,
    )
    try:
        result = solve(cfg, _kernels(), progress, run_preflight=PREFLIGHT)
    except BaseException:
        # remove a directory that this call created and left empty (§11.2)
        if created and out_dir.is_dir() and not any(out_dir.iterdir()):
            out_dir.rmdir()
        raise
    write_solve_outputs(result)
    print(format_summary(result))
    if result.interrupted:
        return EXIT_INTERRUPTED
    if not result.reencrypt_ok:
        return 1
    return 0 if result.solved else 1


def _result_key(directory: Path) -> tuple[str, tuple[int, ...]]:
    path = directory / "key.json"
    try:
        meta = json.loads(read_text_file(path))
        square = str(meta["square"]["key"])
        positions = tuple(int(x) for x in meta["transposition"]["positions"])
    except (ValueError, KeyError, TypeError):
        raise InputError(f"{path} is not an ADFGVX solve result") from None
    if not is_positions(positions):
        raise InputError(f"{path} is not an ADFGVX solve result")
    return square, positions


def cmd_check(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    ciphertext = validate_ciphertext(read_text_file(args.ciphertext_file))
    keyed = (args.square, args.keyword, args.order, args.plaintext)
    if args.result is not None and any(x is not None for x in keyed):
        raise UsageError("give either --result DIR or --square S (--keyword W | --order LIST) "
                         "--plaintext FILE")
    if args.result is None and any(x is not None for x in keyed) and (
            args.square is None or args.plaintext is None
            or (args.keyword is None and args.order is None)):
        raise UsageError("--square, --keyword or --order, and --plaintext must be given "
                         "together")
    for w in ciphertext.warnings:
        progress.warn(w)
    for line in format_facts(ciphertext_facts(ciphertext)):
        print(line)
    if args.result is None and args.square is None:
        return 0
    kernels = _kernels()
    if args.result is not None:
        square, positions = _result_key(args.result)
        plaintext_raw = read_text_file(args.result / "plaintext.txt")
    else:
        normalised = normalise_square(args.square)
        key = resolve_key(args, kernels)
        plaintext_raw = read_text_file(args.plaintext)
        _warn_all(progress, normalised.warnings, key.warnings)
        square, positions = normalised.square, key.positions
    plaintext = normalise_plaintext(plaintext_raw).text
    mismatch = verify_reencryption(plaintext, square, positions, ciphertext.text, kernels)
    if mismatch is None:
        print("re-encryption: OK")
        return 0
    print(f"re-encryption: MISMATCH at letter {mismatch}")
    return VerificationFailed.exit_code


def cmd_morse(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    v = validate_ciphertext(read_input(args), require_even=False)  # D24: odd allowed
    for w in v.warnings:
        progress.warn(w)
    write_output(args, [v.text if v.format is InputFormat.MORSE else encode_morse(v.text)])
    return 0


# ----------------------------------------------------------------------------- parser

def parse_key_lengths(value: str) -> tuple[int, ...]:
    """``a-b`` or a comma list within 1..10 (D27); duplicates removed, order kept."""
    error = argparse.ArgumentTypeError(
        f"--key-lengths must be 'a-b' or a comma list within 1-{MAX_KEY_LENGTH}; got {value!r}")
    text = value.strip()
    try:
        if "-" in text:
            low, high = (int(x) for x in text.split("-"))
            lengths = tuple(range(low, high + 1))
        else:
            lengths = tuple(dict.fromkeys(int(x) for x in text.split(",")))
    except ValueError:
        raise error from None
    if not lengths or any(not 1 <= x <= MAX_KEY_LENGTH for x in lengths):
        raise error
    return lengths


def _key_options(p: argparse.ArgumentParser, *, required: bool) -> None:
    group = p.add_mutually_exclusive_group(required=required)
    group.add_argument("--keyword", default=None, metavar="WORD",
                       help="transposition keyword, 1-10 letters A-Z (§10.3)")
    group.add_argument("--order", default=None, metavar="LIST",
                       help="position numbers per grid column, e.g. '2 3 7 6 5 1 4' or "
                       "2,3,7,6,5,1,4 (D23)")


def _io_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("text", nargs="?", default=None, metavar="TEXT",
                   help="input text (default: -i FILE or stdin)")
    p.add_argument("-i", "--input", type=Path, default=None, metavar="FILE")
    p.add_argument("-o", "--output", type=Path, default=None, metavar="FILE")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m src.adfgvx",
                                     description="ADFGVX encryption, decryption and "
                                     "ciphertext-only attack (CodeTheorie Opgave 3).")
    sub = parser.add_subparsers(dest="command", required=True)

    for name, func, text in (("encrypt", cmd_encrypt, "encrypt a plaintext (letters out)"),
                             ("decrypt", cmd_decrypt, "decrypt a ciphertext (letters or "
                              "Morse)")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--square", required=True, metavar="S",
                       help="6x6 square, 36 symbols A-Z 0-9 row by row (repaired, §10.4)")
        _key_options(p, required=True)
        _io_options(p)
        add_common_options(p)
        p.set_defaults(func=func)

    p = sub.add_parser("solve", help="ciphertext-only attack (phase 1: order, phase 2: square)")
    p.add_argument("ciphertext_file", type=Path, metavar="CIPHERTEXT_FILE")
    p.add_argument("--key-lengths", type=parse_key_lengths, default=config.KEY_LENGTHS,
                   metavar="1-10", help="key lengths to search: a-b or a comma list "
                   "(default 1-10)")
    p.add_argument("--restarts", type=positive_int, default=config.RESTARTS,
                   help=f"phase-1 climbs per key length (default {config.RESTARTS})")
    p.add_argument("--pair-weight", type=float, default=config.PAIR_WEIGHT,
                   help=f"λ of the phase-1 statistic (default {config.PAIR_WEIGHT})")
    p.add_argument("--candidates", type=positive_int, default=config.CANDIDATES,
                   help=f"key lengths passed to phase 2 (default {config.CANDIDATES})")
    p.add_argument("--max-runs", type=positive_int, default=config.MAX_RUNS,
                   help=f"phase-2 runs in total (default {config.MAX_RUNS})")
    p.add_argument("--threshold", type=float, default=config.SOLVED_THRESHOLD,
                   help="'solved' threshold, nats per 4-gram position (default "
                   f"{config.SOLVED_THRESHOLD})")
    p.add_argument("--digit-penalty", type=float, default=config.DIGIT_PENALTY,
                   help=f"nats per digit, <= 0 (default {config.DIGIT_PENALTY})")
    p.add_argument("--t0", type=float, default=config.T0)
    p.add_argument("--t-step", type=float, default=config.T_STEP)
    p.add_argument("--iterations-per-step", type=positive_int,
                   default=config.ITERATIONS_PER_STEP)
    p.add_argument("--split-words", action="store_true",
                   help="also write plaintext_words.txt (heuristic, needs wordninja)")
    add_common_options(p, seed=True, workers=True, data_dir=True, languages=True, out=True)
    p.set_defaults(func=cmd_solve)

    p = sub.add_parser("check", help="ciphertext facts and the re-encryption check")
    p.add_argument("ciphertext_file", type=Path, metavar="CIPHERTEXT_FILE")
    p.add_argument("--result", type=Path, default=None, metavar="DIR",
                   help="solve output directory (key.json + plaintext.txt)")
    p.add_argument("--square", default=None, metavar="S")
    _key_options(p, required=False)
    p.add_argument("--plaintext", type=Path, default=None, metavar="FILE")
    add_common_options(p)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("morse", help="convert Morse <-> ADFGVX letters (direction detected)")
    _io_options(p)
    add_common_options(p)
    p.set_defaults(func=cmd_morse)
    return parser


def morse_argv(argv: Sequence[str]) -> list[str]:
    """Let a Morse TEXT argument that starts with '-' be given without ``--``: such a
    token (only '.', '-', '/' and whitespace; never an option name) is moved behind a
    ``--`` at the end of the arguments."""
    args = list(argv)
    if "--" in args:
        return args
    morse = [a for a in args if a not in ("-", "--") and _MORSE_ARG.fullmatch(a)
             and a.startswith("-")]
    if len(morse) != 1:
        return args
    args.remove(morse[0])
    return [*args, "--", morse[0]]


def _dispatch(args: argparse.Namespace) -> int:
    try:
        result: int = args.func(args)
    except NotImplementedError as exc:
        ref = kernel_for_stub(exc)
        if ref is None:
            raise
        raise KernelNotImplemented(ref.id, ref.function, ref.module) from None
    return result


def main(argv: Sequence[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    return run_main(_dispatch, build_parser(), morse_argv(raw))


if __name__ == "__main__":
    sys.exit(main())
