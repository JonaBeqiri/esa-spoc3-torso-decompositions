import random

from src.elimination import WIDTH_LIMIT
from src.evaluation import evaluate_solution


def local_search(graph, permutation, t=0,
                 iterations=50, seed=42):

    rng = random.Random(seed)

    best_permutation = permutation.copy()

    _, best_width, best_full_width = evaluate_solution(
        graph, best_permutation, t
    )

    for _ in range(iterations):

        candidate = best_permutation.copy()

        i, j = rng.sample(range(len(candidate)), 2)

        candidate[i], candidate[j] = candidate[j], candidate[i]

        _, width, full_width = evaluate_solution(
            graph, candidate, t, limit=WIDTH_LIMIT
        )

        if full_width <= WIDTH_LIMIT and width <= best_width:

            best_permutation = candidate
            best_width = width
            best_full_width = full_width

    return best_permutation