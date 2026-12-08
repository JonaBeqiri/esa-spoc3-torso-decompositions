import networkx as nx
from src.evaluation import evaluate_solution


def test_esa_official_example():

    G = nx.Graph()

    G.add_edges_from([
        (0, 1),
        (0, 2),
        (1, 6),
        (2, 8),
        (3, 8),
        (3, 9),
        (4, 5),
        (4, 6),
        (4, 7)
    ])

    permutation = [0, 1, 2, 4, 5, 3, 6, 8, 9, 7]

    t = 6

    size, width, full_width = evaluate_solution(
        G, permutation, t
    )

    assert size == 4
    assert width == 2
    assert full_width == 3
