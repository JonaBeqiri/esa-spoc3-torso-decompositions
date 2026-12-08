import networkx as nx

from src.elimination import min_degree_order


def greedy_min_degree(graph):
    """Minimum-degree elimination order, ties broken by smallest vertex."""

    return min_degree_order(graph)


if __name__ == "__main__":

    G = nx.Graph()

    G.add_edges_from([
        ("A", "X"),
        ("X", "B"),
        ("X", "C")
    ])

    permutation = greedy_min_degree(G)

    print("Greedy permutation:", permutation)
