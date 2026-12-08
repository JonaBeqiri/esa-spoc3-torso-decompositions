import random
from itertools import combinations

import networkx as nx
import pytest

from src.elimination import elimination_widths, min_degree_order
from src.greedy import greedy_min_degree
from src.randomized_greedy import randomized_greedy


def reference_widths(graph, permutation):
    """Straightforward networkx elimination, used as ground truth."""

    G = graph.copy()
    widths = []

    for vertex in permutation:
        neighbors = list(G.neighbors(vertex))
        widths.append(len(neighbors))
        G.add_edges_from(combinations(neighbors, 2))
        G.remove_node(vertex)

    return widths


def reference_min_degree(graph, rng=None):
    """Straightforward networkx minimum-degree order, used as ground truth."""

    G = graph.copy()
    order = []

    while G.number_of_nodes():

        if rng is None:
            vertex = min(G.nodes(), key=lambda v: (G.degree(v), v))
        else:
            low = min(d for _, d in G.degree())
            vertex = rng.choice([v for v, d in G.degree() if d == low])

        neighbors = list(G.neighbors(vertex))
        G.add_edges_from(combinations(neighbors, 2))
        G.remove_node(vertex)
        order.append(vertex)

    return order


def random_graphs():
    return [
        nx.gnm_random_graph(40, 80, seed=1),
        nx.gnm_random_graph(60, 300, seed=2),
        nx.connected_watts_strogatz_graph(50, 6, 0.3, seed=3),
        nx.complete_graph(8),
        nx.path_graph(12),
    ]


@pytest.mark.parametrize("graph", random_graphs())
def test_widths_match_reference(graph):

    rng = random.Random(0)

    for _ in range(5):
        permutation = list(graph.nodes())
        rng.shuffle(permutation)

        assert elimination_widths(graph, permutation) == \
            reference_widths(graph, permutation)


@pytest.mark.parametrize("graph", random_graphs())
def test_min_degree_matches_reference(graph):

    assert greedy_min_degree(graph) == reference_min_degree(graph)


@pytest.mark.parametrize("graph", random_graphs())
def test_randomized_greedy_matches_reference(graph):

    for seed in (1, 2, 3):
        assert randomized_greedy(graph, seed=seed) == \
            reference_min_degree(graph, random.Random(seed))


def test_limit_stops_early():

    graph = nx.complete_graph(10)
    permutation = list(graph.nodes())

    assert elimination_widths(graph, permutation, limit=8) is None
    assert elimination_widths(graph, permutation, limit=9) == \
        list(range(9, -1, -1))


def test_order_is_permutation():

    graph = nx.gnm_random_graph(30, 60, seed=4)

    assert sorted(min_degree_order(graph)) == sorted(graph.nodes())
