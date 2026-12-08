from src.elimination import elimination_widths


def evaluate_thresholds(graph, permutation, limit=None):
    """Torso size and width for every threshold t = 0..n-1.

    With limit, returns None if the full width exceeds it.
    """

    n = graph.number_of_nodes()

    if len(permutation) != n or set(permutation) != set(graph.nodes()):
        raise ValueError("Invalid permutation")

    widths = elimination_widths(graph, permutation, limit)

    if widths is None:
        return None

    results = []
    max_width = 0

    for t in range(n - 1, -1, -1):

        max_width = max(max_width, widths[t])

        results.append({
            "threshold": t,
            "torso_size": n - t,
            "torso_width": max_width
        })

    return results[::-1]