import pytest

from src.hypervolume import calculate_hypervolume
from src.pareto import pareto_frontier
from src.selection import select_solutions


def point(size, width, **extra):
    return {"torso_size": size, "torso_width": width, **extra}


def test_pareto_removes_dominated_points():

    points = [
        point(10, 6),
        point(10, 8),   # same size, wider: dominated
        point(7, 3),
        point(6, 5),    # smaller and wider than (7, 3): dominated
        point(4, 1),
    ]

    frontier = pareto_frontier(points)

    assert [(p["torso_size"], p["torso_width"]) for p in frontier] == \
        [(10, 6), (7, 3), (4, 1)]


def test_pareto_keeps_single_point():

    assert pareto_frontier([point(5, 2)]) == [point(5, 2)]


def test_hypervolume_known_value():

    frontier = [point(10, 6), point(7, 3), point(4, 1)]

    # 10 * (10 - 6) + 7 * (6 - 3) + 4 * (3 - 1)
    assert calculate_hypervolume(frontier, reference_width=10) == 69


def test_hypervolume_empty():

    assert calculate_hypervolume([]) == 0


def test_hypervolume_ignores_dominated_points():

    frontier = [point(10, 6), point(7, 3), point(4, 1)]

    assert calculate_hypervolume(
        frontier + [point(6, 5)], reference_width=10
    ) == calculate_hypervolume(frontier, reference_width=10)


def test_hypervolume_point_beyond_reference():

    assert calculate_hypervolume([point(5, 12)], reference_width=10) == 0


def frontier_of(n):
    return [point(size, size - 1) for size in range(n, 0, -1)]


def test_selection_respects_limit():

    archive = frontier_of(50)

    selected = select_solutions(archive, max_solutions=20, reference_width=50)

    assert len(selected) == 20
    assert all(p in archive for p in selected)


def test_selection_keeps_small_archive():

    archive = frontier_of(5)

    assert select_solutions(archive, max_solutions=20) == archive


def test_selection_keeps_most_hypervolume():

    archive = frontier_of(50)
    selected = select_solutions(archive, max_solutions=20, reference_width=50)

    full = calculate_hypervolume(archive, reference_width=50)
    kept = calculate_hypervolume(selected, reference_width=50)

    assert kept <= full
    assert kept >= 0.9 * full


@pytest.mark.parametrize("max_solutions", [1, 3, 10])
def test_selection_sizes(max_solutions):

    selected = select_solutions(
        frontier_of(30), max_solutions=max_solutions, reference_width=30
    )

    assert len(selected) == max_solutions


def official_hypervolume(points, n):
    """ESA's score as a hypervolume: fitness (width, t), both minimised,
    reference point (n, n), as in the challenge's evaluation code."""

    fitness = sorted({(p["torso_width"], n - p["torso_size"]) for p in points})
    hv, best_t = 0, n

    for width, t in fitness:
        if width < n and t < best_t:
            hv += (n - width) * (best_t - t)
            best_t = t

    return hv


@pytest.mark.parametrize("seed", range(5))
def test_hypervolume_matches_official_formula(seed):

    import random

    rng = random.Random(seed)
    n = 200
    points = [point(rng.randint(1, n), rng.randint(0, n - 1)) for _ in range(40)]

    assert calculate_hypervolume(points, reference_width=n) == \
        official_hypervolume(points, n)
