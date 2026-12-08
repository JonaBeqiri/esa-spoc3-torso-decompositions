import random
import math

from src.elimination import WIDTH_LIMIT
from src.evaluation import evaluate_solution


def simulated_annealing(graph, permutation, t=0,
                        iterations=1000, temperature=5.0,
                        cooling_rate=0.995, seed=42):

    rng = random.Random(seed)

    current = permutation.copy()

    _, current_width, _ = evaluate_solution(
        graph, current, t
    )

    best = current.copy()
    best_width = current_width

    for _ in range(iterations):

        candidate = current.copy()

        i, j = rng.sample(range(len(candidate)), 2)

        candidate[i], candidate[j] = candidate[j], candidate[i]

        _, width, full_width = evaluate_solution(
            graph, candidate, t, limit=WIDTH_LIMIT
        )

        delta = width - current_width

        if full_width <= WIDTH_LIMIT:

            if delta <= 0 or rng.random() < math.exp(
                -delta / temperature
            ):

                current = candidate
                current_width = width

                if current_width < best_width:

                    best = current.copy()
                    best_width = current_width

        temperature *= cooling_rate

    return best