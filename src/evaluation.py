from src.elimination import elimination_widths


def evaluate_solution(graph, permutation, t, limit=None):
    """Return (torso_size, torso_width, full_width).

    With limit, a permutation whose full width exceeds it is not finished;
    its widths are returned as infinity.
    """

    n = graph.number_of_nodes()

    if len(permutation) != n or set(permutation) != set(graph.nodes()):
        raise ValueError("Invalid permutation")

    if not isinstance(t, int) or not 0 <= t < n:
        raise ValueError("Invalid threshold")

    widths = elimination_widths(graph, permutation, limit)

    if widths is None:
        return n - t, float("inf"), float("inf")

    torso_size = n - t
    torso_width = max(widths[t:])
    full_width = max(widths)

    return torso_size, torso_width, full_width


if __name__ == "__main__":

    import networkx as nx

    G = nx.Graph()

    G.add_edges_from([
        ("A", "X"),
        ("X", "B"),
        ("X", "C")
    ])

    permutation = ["X", "A", "B", "C"]
    t = 1

    size, width, full_width = evaluate_solution(
        G, permutation, t
    )

    print("Torso size:", size)
    print("Torso width:", width)
    print("Full width:", full_width)