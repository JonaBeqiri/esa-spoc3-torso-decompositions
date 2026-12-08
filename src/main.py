import argparse
from pathlib import Path
from time import perf_counter

from src.archive import add_to_archive
from src.elimination import WIDTH_LIMIT
from src.export import export_submission
from src.graph import load_graph
from src.greedy import greedy_min_degree
from src.hypervolume import calculate_hypervolume
from src.local_search import local_search
from src.multi_objective import multi_objective_search
from src.pareto import pareto_frontier
from src.randomized_greedy import randomized_greedy
from src.selection import select_solutions
from src.simulated_annealing import simulated_annealing
from src.threshold import evaluate_thresholds
from src.validation import validate_submission


ROOT = Path(__file__).resolve().parent.parent

# Graph file name -> problem id on the ESA Optimise platform.
INSTANCES = {
    "easy": "small-graph",
    "medium": "medium-graph",
    "hard": "large-graph",
}

# Print every random start individually up to this many starts.
MAX_SEED_LINES = 10


def timed(function, *args, **kwargs):
    """Call function and return (result, seconds taken)."""

    start = perf_counter()
    result = function(*args, **kwargs)
    return result, perf_counter() - start


def section(title):
    print(f"\n--- {title} ---")


def print_frontier(frontier):

    for result in frontier:
        print(
            f"Threshold: {result['threshold']}"
            f" | Size: {result['torso_size']}"
            f" | Width: {result['torso_width']}"
        )


def run(instance, ls_iterations=50, sa_iterations=50,
        mo_iterations=100, seeds=(1, 2, 3, 4, 5),
        max_solutions=20):

    problem = INSTANCES[instance]

    G = load_graph(ROOT / "data" / "esa_instances" / f"{instance}.gr")
    n = G.number_of_nodes()

    print(f"ESA {instance.upper()} GRAPH ({problem})")
    print(f"Nodes: {n} | Edges: {G.number_of_edges()}")

    # Every frontier uses the same reference point (width n, as in the
    # official score) so the hypervolumes can be compared with each other.
    def hypervolume(frontier):
        return calculate_hypervolume(frontier, reference_width=n)

    def report(name, permutation, seconds):
        """Print one summary line for a permutation and return its HV."""

        results = evaluate_thresholds(G, permutation)
        full_width = results[0]["torso_width"]
        frontier = pareto_frontier(results)
        hv = hypervolume(frontier)

        note = f"  (exceeds {WIDTH_LIMIT})" if full_width > WIDTH_LIMIT else ""

        print(
            f"{name:<20} | Full width: {full_width:>3}"
            f" | Pareto points: {len(frontier):>4}"
            f" | HV: {hv:>9} | {seconds:7.2f} s{note}"
        )

        return hv, full_width

    # 1. SINGLE-PERMUTATION METHODS
    # Greedy gives the starting point; the three searches improve on it.

    section("METHODS")

    greedy, seconds = timed(greedy_min_degree, G)
    report("Greedy", greedy, seconds)

    improved, seconds = timed(
        local_search, G, greedy,
        t=0, iterations=ls_iterations, seed=42
    )
    report(f"Local search ({ls_iterations})", improved, seconds)

    annealed, seconds = timed(
        simulated_annealing, G, greedy,
        t=0, iterations=sa_iterations,
        temperature=5.0, cooling_rate=0.995, seed=42
    )
    report(f"Annealing ({sa_iterations})", annealed, seconds)

    (multi, _, _), seconds = timed(
        multi_objective_search, G, greedy,
        iterations=mo_iterations, seed=42
    )
    report(f"Multi-obj. ({mo_iterations})", multi, seconds)

    # 2. RANDOMIZED GREEDY FROM SEVERAL SEEDS

    section(f"RANDOMIZED GREEDY ({len(seeds)} starts)")

    random_permutations = []
    best_hv, best_seed = -1, None

    for seed in seeds:

        permutation, seconds = timed(randomized_greedy, G, seed=seed)

        if len(seeds) <= MAX_SEED_LINES:
            hv, full_width = report(f"Seed {seed}", permutation, seconds)
        else:
            results = evaluate_thresholds(G, permutation)
            full_width = results[0]["torso_width"]
            hv = hypervolume(pareto_frontier(results))

        if full_width > WIDTH_LIMIT:
            continue

        random_permutations.append(permutation)

        if hv > best_hv:
            best_hv, best_seed = hv, seed

    print(
        f"Valid starts: {len(random_permutations)}/{len(seeds)}"
        f" | Best HV: {best_hv} (seed {best_seed})"
    )

    # 3. GLOBAL PARETO ARCHIVE
    # Every threshold of every permutation is a candidate solution.

    section("GLOBAL PARETO ARCHIVE")

    archive = []

    for permutation in [greedy, improved, annealed, multi] + random_permutations:
        archive = add_to_archive(G, permutation, archive)

    if not archive:
        raise RuntimeError(
            f"No permutation has full width <= {WIDTH_LIMIT}; nothing to submit."
        )

    archive_hv = hypervolume(archive)

    print(f"Pareto points: {len(archive)} | HV: {archive_hv}")

    # 4. SELECT AT MOST 20 POINTS (ESA LIMIT)

    section(f"SELECTED SOLUTIONS (max {max_solutions})")

    selected = select_solutions(
        archive, max_solutions=max_solutions, reference_width=n
    )
    selected_hv = hypervolume(selected)

    print_frontier(selected)
    print(
        f"Selected: {len(selected)} | HV: {selected_hv}"
        f" | Loss vs archive: {archive_hv - selected_hv}"
    )

    # 5. EXPORT AND VALIDATE THE WRITTEN FILE

    section("EXPORT AND VALIDATION")

    submission_path = export_submission(
        selected,
        problem=problem,
        output_path=ROOT / "results" / f"{instance}_submission.json"
    )

    print("Saved to:", submission_path)

    validate_submission(G, submission_path, problem)

    return submission_path


def parse_args():

    parser = argparse.ArgumentParser(
        description="Torso decomposition pipeline for ESA SpOC-3."
    )

    parser.add_argument(
        "--instance",
        choices=[*INSTANCES, "all"],
        default="medium",
        help="Graph to solve (default: medium)."
    )
    parser.add_argument("--ls-iterations", type=int, default=50)
    parser.add_argument("--sa-iterations", type=int, default=50)
    parser.add_argument("--mo-iterations", type=int, default=100)

    starts = parser.add_mutually_exclusive_group()
    starts.add_argument(
        "--random-starts",
        type=int,
        default=5,
        metavar="N",
        help="Run randomized greedy with seeds 1..N (default: 5)."
    )
    starts.add_argument(
        "--seeds",
        type=int,
        nargs="+",
        help="Explicit seeds for randomized greedy (instead of --random-starts)."
    )

    return parser.parse_args()


def main():

    args = parse_args()

    seeds = args.seeds or list(range(1, args.random_starts + 1))
    instances = list(INSTANCES) if args.instance == "all" else [args.instance]

    for index, instance in enumerate(instances):

        if index:
            print("\n" + "=" * 60 + "\n")

        _, seconds = timed(
            run,
            instance,
            ls_iterations=args.ls_iterations,
            sa_iterations=args.sa_iterations,
            mo_iterations=args.mo_iterations,
            seeds=seeds
        )

        print(f"\nTotal time for {instance}: {seconds:.2f} seconds")


if __name__ == "__main__":
    main()
