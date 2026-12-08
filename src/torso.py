import networkx as nx
from itertools import combinations


def build_torso(graph, selected):

    selected = set(selected)

    if not selected.issubset(graph.nodes):
        raise ValueError("Invalid selected vertices")

    torso = graph.subgraph(selected).copy()

    outside = set(graph.nodes()) - selected

    for component in nx.connected_components(
        graph.subgraph(outside)
    ):
        neighbors = set()

        for vertex in component:
            neighbors.update(
                set(graph.neighbors(vertex)) & selected
            )

        torso.add_edges_from(combinations(neighbors, 2))

    return torso


if __name__ == "__main__":

    G = nx.Graph()

    G.add_edges_from([
        ("A", "X"),
        ("X", "B"),
        ("X", "C")
    ])

    selected = {"A", "B", "C"}

    T = build_torso(G, selected)

    print("Original nodes:", G.number_of_nodes())
    print("Original edges:", G.number_of_edges())

    print("Torso nodes:", T.number_of_nodes())
    print("Torso edges:", T.number_of_edges())
    print("Connections:", list(T.edges()))