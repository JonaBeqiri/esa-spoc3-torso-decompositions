def pareto_frontier(results):

    sorted_results = sorted(
        results,
        key=lambda r: (-r["torso_size"], r["torso_width"])
    )

    frontier = []
    best_width = float("inf")

    for result in sorted_results:

        if result["torso_width"] < best_width:

            frontier.append(result)
            best_width = result["torso_width"]

    return frontier