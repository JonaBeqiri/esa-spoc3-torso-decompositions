from src.elimination import WIDTH_LIMIT
from src.threshold import evaluate_thresholds
from src.pareto import pareto_frontier


def add_to_archive(graph, permutation, archive):

    results = evaluate_thresholds(
        graph, permutation, limit=WIDTH_LIMIT
    )

    if results is None:
        return archive

    full_width = results[0]["torso_width"]

    frontier = pareto_frontier(results)

    for result in frontier:

        solution = {
            "threshold": result["threshold"],
            "torso_size": result["torso_size"],
            "torso_width": result["torso_width"],
            "full_width": full_width,
            "permutation": permutation.copy()
        }

        archive.append(solution)

    return pareto_frontier(archive)