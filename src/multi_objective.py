import random

from src.elimination import WIDTH_LIMIT
from src.threshold import evaluate_thresholds
from src.pareto import pareto_frontier
from src.hypervolume import calculate_hypervolume


def evaluate_permutation(graph, permutation):

    results = evaluate_thresholds(graph, permutation, limit=WIDTH_LIMIT)

    if results is None:
        return -1, []

    frontier = pareto_frontier(results)

    hv = calculate_hypervolume(frontier)

    return hv, frontier


def multi_objective_search(graph, permutation,
                           iterations=100, seed=42):

    rng = random.Random(seed)

    best_permutation = permutation.copy()

    best_hv, best_frontier = evaluate_permutation(
        graph, best_permutation
    )

    for _ in range(iterations):

        candidate = best_permutation.copy()

        i, j = rng.sample(range(len(candidate)), 2)

        candidate[i], candidate[j] = candidate[j], candidate[i]

        hv, frontier = evaluate_permutation(
            graph, candidate
        )

        if hv >= 0 and hv >= best_hv:

            best_permutation = candidate
            best_hv = hv
            best_frontier = frontier

    return best_permutation, best_frontier, best_hv