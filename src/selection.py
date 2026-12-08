from src.hypervolume import calculate_hypervolume


def select_solutions(archive, max_solutions=20,
                     reference_width=None):

    selected = archive.copy()

    if reference_width is None:
        reference_width = max(
            point["torso_size"] for point in archive
        ) if archive else 0

    while len(selected) > max_solutions:

        total_hv = calculate_hypervolume(
            selected,
            reference_width=reference_width
        )

        contributions = []

        for i in range(len(selected)):

            remaining = selected[:i] + selected[i + 1:]

            hv_without = calculate_hypervolume(
                remaining,
                reference_width=reference_width
            )

            contribution = total_hv - hv_without

            contributions.append(contribution)

        remove_index = contributions.index(
            min(contributions)
        )

        selected.pop(remove_index)

    return selected