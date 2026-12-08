import networkx as nx
from pathlib import Path


def load_graph(file_path):
    """Load an ESA edge-list graph.

    The challenge guarantees vertices 0..n-1 with n-1 the largest label;
    this is checked so permutations and thresholds stay consistent.
    """

    graph = nx.read_edgelist(
        file_path,
        nodetype=int,
        create_using=nx.Graph()
    )

    n = graph.number_of_nodes()

    if set(graph.nodes()) != set(range(n)):
        raise ValueError(
            f"{file_path}: vertices must be exactly 0..{n - 1}"
        )

    return graph


if __name__ == "__main__":

    data_dir = (
        Path(__file__).resolve().parent.parent
        / "data" / "esa_instances"
    )

    for level in ["easy", "medium", "hard"]:

        file_path = data_dir / f"{level}.gr"

        G = load_graph(file_path)

        print(f"\n{level.upper()} GRAPH")
        print("Nodes:", G.number_of_nodes())
        print("Edges:", G.number_of_edges())