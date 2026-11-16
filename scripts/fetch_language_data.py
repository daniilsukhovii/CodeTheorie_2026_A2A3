"""Fetch the CT2 language statistics into data/ct2/ (SPEC.md §6.5).

Usage: python scripts/fetch_language_data.py [--data-dir data] [--n 1 2 3 4 5] [--force]

Sparse, blob-less clone of CrypTool-2 (folder LanguageStatistics), copies
{nl,en,de,fr,es,it}-{n}gram-nocs.gz, writes data/ct2/SOURCE.json (URL, commit, date,
sha256 per file), validates every file and prints the commit hash. Idempotent: when all
requested files are present and match SOURCE.json, no network access happens.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codetheorie.common.errors import CodetheorieError
from codetheorie.common.fetch import fetch_ct2
from codetheorie.common.langdata import LANGUAGES


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--n", type=int, nargs="+", default=[1, 2, 3, 4, 5],
                        choices=[1, 2, 3, 4, 5], metavar="N")
    parser.add_argument("--force", action="store_true", help="download even if up to date")
    args = parser.parse_args(argv)
    try:
        fetch_ct2(args.data_dir, LANGUAGES, sorted(set(args.n)), force=args.force)
    except CodetheorieError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return exc.exit_code
    return 0


if __name__ == "__main__":
    sys.exit(main())
