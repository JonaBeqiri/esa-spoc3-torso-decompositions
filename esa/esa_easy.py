"""Build and check the ESA submission for the easy graph (small-graph).

Usage (from the project root):
    python esa/esa_easy.py                  # run the pipeline, write and validate
    python esa/esa_easy.py --validate-only  # only check results/easy_submission.json
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.graph import load_graph  # noqa: E402
from src.main import INSTANCES, run  # noqa: E402
from src.validation import validate_submission  # noqa: E402


INSTANCE = "easy"


def main():

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate the existing submission file."
    )
    parser.add_argument("--ls-iterations", type=int, default=200)
    parser.add_argument("--sa-iterations", type=int, default=200)
    parser.add_argument("--mo-iterations", type=int, default=300)
    args = parser.parse_args()

    submission_path = ROOT / "results" / f"{INSTANCE}_submission.json"

    if args.validate_only:

        if not submission_path.exists():
            sys.exit(f"Missing {submission_path}; run without --validate-only first.")

        graph = load_graph(ROOT / "data" / "esa_instances" / f"{INSTANCE}.gr")
        validate_submission(graph, submission_path, INSTANCES[INSTANCE])
        return

    run(
        INSTANCE,
        ls_iterations=args.ls_iterations,
        sa_iterations=args.sa_iterations,
        mo_iterations=args.mo_iterations
    )


if __name__ == "__main__":
    main()
