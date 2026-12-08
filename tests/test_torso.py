import networkx as nx
from src.torso import build_torso


def test_star_graph():
    G = nx.Graph()
    G.add_edges_from([
        ("A", "X"),
        ("X", "B"),
        ("X", "C")
    ])

    T = build_torso(G, {"A", "B", "C"})

    assert T.number_of_nodes() == 3
    assert T.number_of_edges() == 3
    assert T.has_edge("A", "B")
    assert T.has_edge("A", "C")
    assert T.has_edge("B", "C")


def test_path_graph():
    G = nx.path_graph(["A", "X", "Y", "B"])

    T = build_torso(G, {"A", "B"})

    assert T.number_of_nodes() == 2
    assert T.has_edge("A", "B")


def test_all_vertices():
    G = nx.path_graph(5)

    T = build_torso(G, set(G.nodes()))

    assert nx.utils.graphs_equal(G, T)


def test_empty_selection():
    G = nx.path_graph(5)

    T = build_torso(G, set())

    assert T.number_of_nodes() == 0
    assert T.number_of_edges() == 0


def test_disconnected_graph():
    G = nx.Graph()
    G.add_edges_from([
        ("A", "X"),
        ("B", "Y")
    ])

    T = build_torso(G, {"A", "B"})

    assert T.number_of_nodes() == 2
    assert T.number_of_edges() == 0