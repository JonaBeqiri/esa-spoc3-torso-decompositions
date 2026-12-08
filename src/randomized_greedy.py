import random

from src.elimination import min_degree_order


def randomized_greedy(graph, seed=42):
    """Minimum-degree elimination order with random tie-breaking."""

    return min_degree_order(graph, random.Random(seed))
