"""Run the full torso-decomposition pipeline on one ESA instance.

Usage:
    python -m src.main                     # medium graph (default)
    python -m src.main --instance hard
    python -m src.main --instance all      # easy, medium and hard
    python -m src.main --instance easy --ls-iterations 200 --mo-iterations 300
    python -m src.main --instance medium --random-starts 30
"""

import argparse
from pathlib import Path
from time import perf_counter

from src.graph import load_graph
from src.greedy import greedy_min_degree
from src.evaluation import evaluate_solution
from src.threshold import evaluate_thresholds
from src.pareto import pareto_frontier
from src.local_search import local_search
from src.simulated_annealing import simulated_annealing
from src.hypervolume import calculate_hypervolume
from src.multi_objective import multi_objective_search
from src.randomized_greedy import randomized_greedy
from src.archive import add_to_archive
from src.selection import select_solutions
from src.export import export_submission
from src.validation import validate_submission
from src.elimination import WIDTH_LIMIT


ROOT = Path(__file__).resolve().parent.parent

# Graph file name -> problem id on the ESA Optimise platform.
INSTANCES = {
    "easy": "small-graph",
    "medium": "medium-graph",
    "hard": "large-graph",
}


def print_frontier(frontier, full_width=False):

    for result in frontier:

        line = (
            f"Threshold: {result['threshold']}"
            f" | Size: {result['torso_size']}"
            f" | Width: {result['torso_width']}"
        )

        if full_width:
            line += f" | Full Width: {result['full_width']}"

        print(line)


def run(instance, ls_iterations=50, sa_iterations=50,
        mo_iterations=100, seeds=(1, 2, 3, 4, 5),
        max_solutions=20):

    problem = INSTANCES[instance]

    # LOAD GRAPH

    G = load_graph(ROOT / "data" / "esa_instances" / f"{instance}.gr")
    n = G.number_of_nodes()

    # Every frontier is measured against the same reference point so the
    # hypervolumes below can be compared with each other.
    def hypervolume(frontier):
        return calculate_hypervolume(frontier, reference_width=n)

    print(f"ESA {instance.upper()} GRAPH ({problem})")

    print("Nodes:", n)
    print("Edges:", G.number_of_edges())

    # GREEDY MINIMUM DEGREE

    start = perf_counter()

    permutation = greedy_min_degree(G)

    end = perf_counter()

    t = 0

    size, width, full_width = evaluate_solution(G, permutation, t)

    print("\n--- GREEDY RESULTS ---")

    print("Permutation length:", len(permutation))
    print("Threshold:", t)
    print("Torso size:", size)
    print("Torso width:", width)
    print("Full width:", full_width)
    print("Execution time:", round(end - start, 4), "seconds")

    if full_width > WIDTH_LIMIT:
        print(f"WARNING: greedy full width exceeds {WIDTH_LIMIT}")

    # THRESHOLD ANALYSIS

    results = evaluate_thresholds(G, permutation)

    print("\n--- THRESHOLD ANALYSIS ---")

    for result in results[::100]:

        print(
            "Threshold:", result["threshold"],
            "| Size:", result["torso_size"],
            "| Width:", result["torso_width"]
        )

    # PARETO FRONTIER

    frontier = pareto_frontier(results)

    print("\n--- PARETO FRONTIER ---")
    print("Number of solutions:", len(frontier))

    print_frontier(frontier)

    # LOCAL SEARCH

    print("\n--- LOCAL SEARCH ---")

    start = perf_counter()

    improved_permutation = local_search(
        G,
        permutation,
        t=0,
        iterations=ls_iterations,
        seed=42
    )

    end = perf_counter()

    size, width, full_width = evaluate_solution(
        G, improved_permutation, 0
    )

    print("Iterations:", ls_iterations)
    print("Torso size:", size)
    print("Torso width:", width)
    print("Full width:", full_width)
    print("Execution time:", round(end - start, 4), "seconds")

    # SIMULATED ANNEALING

    print("\n--- SIMULATED ANNEALING ---")

    start = perf_counter()

    sa_permutation = simulated_annealing(
        G,
        permutation,
        t=0,
        iterations=sa_iterations,
        temperature=5.0,
        cooling_rate=0.995,
        seed=42
    )

    end = perf_counter()

    size, width, full_width = evaluate_solution(G, sa_permutation, 0)

    print("Iterations:", sa_iterations)
    print("Torso size:", size)
    print("Torso width:", width)
    print("Full width:", full_width)
    print("Execution time:", round(end - start, 4), "seconds")

    # HYPERVOLUME COMPARISON

    print("\n--- HYPERVOLUME COMPARISON ---")

    algorithms = {
        "Greedy": permutation,
        "Local Search": improved_permutation,
        "Simulated Annealing": sa_permutation
    }

    for name, perm in algorithms.items():

        algorithm_frontier = pareto_frontier(
            evaluate_thresholds(G, perm)
        )

        print("\nAlgorithm:", name)
        print("Pareto solutions:", len(algorithm_frontier))
        print("Hypervolume:", hypervolume(algorithm_frontier))

    # MULTI-OBJECTIVE LOCAL SEARCH

    print("\n--- MULTI-OBJECTIVE LOCAL SEARCH ---")

    start = perf_counter()

    mo_permutation, mo_frontier, mo_hv = multi_objective_search(
        G,
        permutation,
        iterations=mo_iterations,
        seed=42
    )

    end = perf_counter()

    print("Iterations:", mo_iterations)
    print("Pareto solutions:", len(mo_frontier))
    print("Hypervolume:", hypervolume(mo_frontier))
    print("Execution time:", round(end - start, 4), "seconds")

    print("\n--- NEW PARETO FRONTIER ---")

    print_frontier(mo_frontier)

    # RANDOMIZED GREEDY

    print("\n--- RANDOMIZED GREEDY ---")

    best_random_hv = -1
    random_permutations = []

    for seed in seeds:

        start = perf_counter()

        random_permutation = randomized_greedy(G, seed=seed)

        results = evaluate_thresholds(G, random_permutation)

        full_width = results[0]["torso_width"]

        end = perf_counter()

        if full_width > WIDTH_LIMIT:
            print(
                f"Seed: {seed} | Full width: {full_width}"
                f" | Skipped: exceeds {WIDTH_LIMIT}"
            )
            continue

        random_permutations.append(random_permutation)

        random_frontier = pareto_frontier(results)

        hv = hypervolume(random_frontier)

        print(
            f"Seed: {seed} | Full width: {full_width}"
            f" | Pareto solutions: {len(random_frontier)}"
            f" | Hypervolume: {hv}"
            f" | Time: {round(end - start, 2)} s"
        )

        best_random_hv = max(best_random_hv, hv)

    print("\nRandom starts:", len(seeds))
    print("Best Randomized Greedy HV:", best_random_hv)

    # GLOBAL PARETO ARCHIVE

    print("\n--- GLOBAL PARETO ARCHIVE ---")

    archive = []

    all_permutations = [
        permutation,
        improved_permutation,
        sa_permutation,
        mo_permutation
    ]

    all_permutations.extend(random_permutations)

    for perm in all_permutations:
        archive = add_to_archive(G, perm, archive)

    if not archive:
        raise RuntimeError(
            f"No permutation has full width <= {WIDTH_LIMIT}; "
            "nothing to submit."
        )

    global_hv = hypervolume(archive)

    print("Permutations evaluated:", len(all_permutations))
    print("Global Pareto solutions:", len(archive))
    print("Global Hypervolume:", global_hv)

    print("\n--- GLOBAL PARETO FRONTIER ---")

    print_frontier(archive, full_width=True)

    # FINAL SOLUTION SELECTION

    print("\n--- FINAL SOLUTION SELECTION ---")

    selected_solutions = select_solutions(
        archive,
        max_solutions=max_solutions,
        reference_width=n
    )

    selected_hv = hypervolume(selected_solutions)

    print("Original solutions:", len(archive))
    print("Selected solutions:", len(selected_solutions))

    print("Original Hypervolume:", global_hv)
    print("Selected Hypervolume:", selected_hv)

    print("Hypervolume loss:", global_hv - selected_hv)

    print("\n--- SELECTED PARETO SOLUTIONS ---")

    print_frontier(selected_solutions)

    # ESA SUBMISSION EXPORT

    print("\n--- ESA SUBMISSION EXPORT ---")

    output_path = ROOT / "results" / f"{instance}_submission.json"

    submission_path = export_submission(
        selected_solutions,
        problem=problem,
        output_path=output_path
    )

    print("Submission saved to:", submission_path)
    print("Decision vectors:", len(selected_solutions))
    print("Hypervolume:", selected_hv)

    # VALIDATE THE FILE THAT WAS WRITTEN

    print("\n--- SUBMISSION VALIDATION ---")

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

        start = perf_counter()

        run(
            instance,
            ls_iterations=args.ls_iterations,
            sa_iterations=args.sa_iterations,
            mo_iterations=args.mo_iterations,
            seeds=seeds
        )

        print(
            f"\nTotal time for {instance}:",
            round(perf_counter() - start, 2), "seconds"
        )


if __name__ == "__main__":
    main()
