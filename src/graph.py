import networkx as nx
from pathlib import Path


def load_graph(file_path):
    graph = nx.read_edgelist(
        file_path,
        nodetype=int,
        create_using=nx.Graph()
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