def calculate_hypervolume(frontier,
                          reference_size=0,
                          reference_width=None):

    if not frontier:
        return 0

    if reference_width is None:
        reference_width = max(
            point["torso_size"] for point in frontier
        )

    points = sorted(
        frontier,
        key=lambda r: r["torso_size"],
        reverse=True
    )

    hypervolume = 0
    current_width = reference_width

    for point in points:

        size = point["torso_size"]
        width = point["torso_width"]

        if size > reference_size and width < current_width:

            hypervolume += (
                (size - reference_size) *
                (current_width - width)
            )

            current_width = width

    return hypervolume


if __name__ == "__main__":

    frontier = [
        {"torso_size": 10, "torso_width": 6},
        {"torso_size": 7, "torso_width": 3},
        {"torso_size": 4, "torso_width": 1}
    ]

    hv = calculate_hypervolume(
        frontier,
        reference_size=0,
        reference_width=10
    )

    print("Hypervolume:", hv)