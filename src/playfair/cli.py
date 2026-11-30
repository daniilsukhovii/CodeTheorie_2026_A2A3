"""Command line: ``python -m src.playfair encrypt|decrypt|solve|check`` (SPEC.md §10)."""

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from src.common.alphabet import AZ, PLAYFAIR25
from src.common.cli_common import (
    EXIT_INTERRUPTED,
    add_common_options,
    default_workers,
    positive_int,
    read_text_file,
    run_main,
)
from src.common.errors import (
    InputError,
    KernelNotImplemented,
    UsageError,
    VerificationFailed,
)
from src.common.langdata import NGramTable
from src.common.progress import Progress
from src.common.results import prepare_out_dir
from src.common.rng import resolve_master_seed
from src.common.text import strip_and_upper
from src.kernels import kernel_for_stub
from src.playfair import config
from src.playfair.attack import SearchParams
from src.playfair.check import (
    ciphertext_facts,
    first_mismatch,
    format_facts,
    validate_ciphertext,
)
from src.playfair.cipher import Variant, normalise_plaintext
from src.playfair.kernels import PlayfairKernels
from src.playfair.solve import SolveConfig, preflight, solve, square_of
from src.playfair.square import Square, format_square

KEY_ERROR = "key may contain only letters"

# Kernels used by the commands; tests may replace this with a bundle of fakes (and then
# switch off the preflight, which always checks the real kernels of the registry).
KERNEL_FACTORY: Callable[[], PlayfairKernels] = PlayfairKernels.default
PREFLIGHT: Callable[[NGramTable], None] | None = preflight


def _kernels() -> PlayfairKernels:
    return KERNEL_FACTORY()


# --------------------------------------------------------------------------- helpers

def resolve_key(args: argparse.Namespace, kernels: PlayfairKernels, progress: Progress) -> Square:
    """SPEC §9.3: --key / --keyword → normalise → K01 → Square (warning if --key changed)."""
    given = args.key if args.key is not None else args.keyword
    letters = strip_and_upper(given, AZ, error_message=KEY_ERROR).text
    key = kernels.square_from_keyword(letters)
    if args.key is not None and key != letters:
        progress.warn(f"key normalised to {key} (J→I, repeated letters removed, missing "
                      "letters appended)")
    return square_of(key, kernels)


def normalise_filler(value: str) -> str:
    """SPEC §10.1 (change 02b): one letter of PLAYFAIR25, case-insensitive; else exit 2."""
    letter = value.upper() if value.isascii() else value
    if len(letter) != 1 or letter not in PLAYFAIR25:
        raise UsageError(config.FILLER_ERROR)
    return letter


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


def _show_square(square: Square, progress: Progress) -> None:
    progress.info(f"key: {square.key}")
    for row in format_square(square.key):
        progress.info(f"  {row}")


# --------------------------------------------------------------------------- commands

def cmd_encrypt(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    filler = normalise_filler(args.filler)
    letters = normalise_plaintext(read_input(args))  # validate input before any kernel
    kernels = _kernels()
    square = resolve_key(args, kernels, progress)
    prepared = kernels.prepare_plaintext(letters, filler)
    if args.verbose:
        _show_square(square, progress)
        pairs = " ".join(prepared[i:i + 2] for i in range(0, len(prepared), 2))
        progress.info(f"prepared: {pairs}")
    write_output(args, [kernels.encrypt_prepared(square, prepared, Variant(args.variant))])
    return 0


def cmd_decrypt(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    filler = normalise_filler(args.filler)
    ciphertext = validate_ciphertext(read_input(args))  # validate input before any kernel
    for w in ciphertext.warnings:
        progress.warn(w)
    kernels = _kernels()
    square = resolve_key(args, kernels, progress)
    if args.verbose:
        _show_square(square, progress)
    plaintext = kernels.decrypt_text(square, ciphertext.text, Variant(args.variant))
    lines = [plaintext]
    if args.clean:
        lines.append(f"clean (heuristic): {kernels.clean_plaintext(plaintext, filler)}")
    write_output(args, lines)
    return 0


def cmd_solve(args: argparse.Namespace) -> int:
    from src.playfair.output import format_summary, write_solve_outputs

    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    filler = normalise_filler(args.filler)
    seed, generated = resolve_master_seed(args.seed)
    # created by this call: the timestamped default, or an --out DIR that did not exist
    created = args.out is None or not args.out.exists()
    out_dir = prepare_out_dir(args.out, prefix="playfair", force=args.force)
    cfg = SolveConfig(
        ciphertext_path=args.ciphertext_file, languages=tuple(args.languages),
        max_runs=args.max_runs, threshold=args.threshold, tie_margin=args.tie_margin,
        seed=seed, seed_generated=generated,
        workers=args.workers if args.workers is not None else default_workers(),
        params=SearchParams(t0=args.t0, t_step=args.t_step,
                            iterations_per_step=args.iterations_per_step,
                            score_letters=args.score_letters, variant=Variant(args.variant)),
        data_dir=args.data_dir, out_dir=out_dir, exhaustive=args.exhaustive, filler=filler,
    )
    try:
        result = solve(cfg, _kernels(), progress, run_preflight=PREFLIGHT)
    except BaseException:
        # do not leave an empty directory behind that this call created (change 05); a
        # directory that existed before the call is never removed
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


def cmd_check(args: argparse.Namespace) -> int:
    progress = Progress(quiet=args.quiet, verbose=args.verbose)
    ciphertext = validate_ciphertext(read_text_file(args.ciphertext_file))
    for w in ciphertext.warnings:
        progress.warn(w)
    for line in format_facts(ciphertext_facts(ciphertext.text)):
        print(line)
    if args.result is None and args.key is None and args.plaintext is None:
        return 0
    kernels = _kernels()
    if args.result is not None:
        if args.key is not None or args.plaintext is not None:
            raise UsageError("give either --result DIR or --key KEY --plaintext FILE")
        try:
            meta = json.loads(read_text_file(args.result / "key.json"))
            key = str(meta["key_found"])
        except (ValueError, KeyError, TypeError):
            raise InputError(f"{args.result / 'key.json'} is not a solve result") from None
        square = square_of(kernels.square_from_keyword(key), kernels)
        plaintext_raw = read_text_file(args.result / "plaintext.txt")
    else:
        if args.key is None or args.plaintext is None:
            raise UsageError("--key and --plaintext must be given together")
        args.keyword = None
        square = resolve_key(args, kernels, progress)
        plaintext_raw = read_text_file(args.plaintext)
    prepared = strip_and_upper(plaintext_raw, AZ, error_message="plaintext file may contain "
                               "only letters").text
    try:
        produced = kernels.encrypt_prepared(square, prepared)
    except ValueError as exc:
        reason = f": {exc}" if str(exc) else ""  # K06 may raise without a message
        raise VerificationFailed(f"re-encryption: MISMATCH (plaintext is not a prepared "
                                 f"plaintext{reason})") from None
    mismatch = first_mismatch(produced, ciphertext.text)
    if mismatch is None:
        print("re-encryption: OK")
        return 0
    print(f"re-encryption: MISMATCH at digraph {mismatch}")
    return VerificationFailed.exit_code


# ----------------------------------------------------------------------------- parser

def _key_options(p: argparse.ArgumentParser) -> None:
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--key", help="25-letter key square, row by row (normalised, D12)")
    group.add_argument("--keyword", help="keyword; the square is built from it (D11)")


def _filler_option(p: argparse.ArgumentParser) -> None:
    p.add_argument("--filler", default=config.FILLER, metavar="LETTER",
                   help="filler letter between equal letters of a pair and as padding "
                   f"(default {config.FILLER}; SPEC §5.3, §5.10)")


def _io_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("text", nargs="?", default=None, metavar="TEXT",
                   help="input text (default: -i FILE or stdin)")
    p.add_argument("-i", "--input", type=Path, default=None, metavar="FILE")
    p.add_argument("-o", "--output", type=Path, default=None, metavar="FILE")
    p.add_argument("--variant", choices=[v.value for v in Variant], default="course")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m src.playfair",
                                     description="Playfair encryption, decryption and "
                                     "ciphertext-only attack (CodeTheorie Opgave 2).")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("encrypt", help="encrypt a plaintext")
    _key_options(p)
    _io_options(p)
    _filler_option(p)
    add_common_options(p)
    p.set_defaults(func=cmd_encrypt)

    p = sub.add_parser("decrypt", help="decrypt a ciphertext")
    _key_options(p)
    _io_options(p)
    p.add_argument("--clean", action="store_true", help="also print the heuristic clean-up")
    _filler_option(p)
    add_common_options(p)
    p.set_defaults(func=cmd_decrypt)

    p = sub.add_parser("solve", help="ciphertext-only attack (simulated annealing)")
    p.add_argument("ciphertext_file", type=Path, metavar="CIPHERTEXT_FILE")
    p.add_argument("--max-runs", type=positive_int, default=config.MAX_RUNS,
                   help=f"total runs over all languages (default {config.MAX_RUNS})")
    p.add_argument("--threshold", type=float, default=config.SOLVED_THRESHOLD,
                   help=f"'solved' threshold, nats per 4-gram (default "
                   f"{config.SOLVED_THRESHOLD})")
    p.add_argument("--tie-margin", type=float, default=config.TIE_MARGIN,
                   help=f"margin for alternatives (default {config.TIE_MARGIN})")
    p.add_argument("--t0", type=float, default=config.T0)
    p.add_argument("--t-step", type=float, default=config.T_STEP)
    p.add_argument("--iterations-per-step", type=int, default=config.ITERATIONS_PER_STEP)
    p.add_argument("--score-letters", type=int, default=config.SCORE_LETTERS)
    p.add_argument("--variant", choices=[v.value for v in Variant], default="course")
    p.add_argument("--exhaustive", action="store_true", default=config.EXHAUSTIVE,
                   help="a solved language gets no more runs; the others continue (SPEC §8.4)")
    _filler_option(p)
    add_common_options(p, seed=True, workers=True, data_dir=True, languages=True, out=True)
    p.set_defaults(func=cmd_solve)

    p = sub.add_parser("check", help="ciphertext facts and the re-encryption check")
    p.add_argument("ciphertext_file", type=Path, metavar="CIPHERTEXT_FILE")
    p.add_argument("--result", type=Path, default=None, metavar="DIR",
                   help="solve output directory (key.json + plaintext.txt)")
    p.add_argument("--key", default=None)
    p.add_argument("--plaintext", type=Path, default=None, metavar="FILE")
    add_common_options(p)
    p.set_defaults(func=cmd_check)
    return parser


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
    return run_main(_dispatch, build_parser(), argv)


if __name__ == "__main__":
    sys.exit(main())
