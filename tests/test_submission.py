import json

import networkx as nx
import pytest

from src.archive import add_to_archive
from src.export import export_submission
from src.greedy import greedy_min_degree
from src.randomized_greedy import randomized_greedy
from src.selection import select_solutions
from src.validation import validate_submission


CHALLENGE = "spoc-3-torso-decompositions"


@pytest.fixture
def graph():
    return nx.connected_watts_strogatz_graph(40, 6, 0.3, seed=7)


@pytest.fixture
def solutions(graph):

    archive = []

    for permutation in [greedy_min_degree(graph)] + [
        randomized_greedy(graph, seed=s) for s in range(1, 6)
    ]:
        archive = add_to_archive(graph, permutation, archive)

    return select_solutions(archive, max_solutions=20)


def test_archive_entries_are_complete(graph, solutions):

    n = graph.number_of_nodes()

    for solution in solutions:
        assert sorted(solution["permutation"]) == list(range(n))
        assert solution["torso_size"] == n - solution["threshold"]
        assert solution["torso_width"] <= solution["full_width"]


def test_export_format(tmp_path, solutions, graph):

    path = export_submission(
        solutions, problem="small-graph", output_path=tmp_path / "out.json"
    )

    data = json.loads(path.read_text(encoding="utf-8"))

    assert len(data) == 1
    assert data[0]["challenge"] == CHALLENGE
    assert data[0]["problem"] == "small-graph"

    vectors = data[0]["decisionVector"]
    assert 1 <= len(vectors) <= 20
    assert all(len(v) == graph.number_of_nodes() + 1 for v in vectors)


def test_export_rejects_too_many_solutions(tmp_path, solutions):

    with pytest.raises(ValueError):
        export_submission(
            solutions * 30, problem="small-graph",
            output_path=tmp_path / "out.json"
        )


def test_export_then_validate(tmp_path, graph, solutions):

    path = export_submission(
        solutions, problem="small-graph", output_path=tmp_path / "out.json"
    )

    results = validate_submission(graph, path, "small-graph")

    assert len(results) == len(solutions)


def test_validate_rejects_wrong_problem(tmp_path, graph, solutions):

    path = export_submission(
        solutions, problem="small-graph", output_path=tmp_path / "out.json"
    )

    with pytest.raises(ValueError):
        validate_submission(graph, path, "medium-graph")


def test_validate_rejects_broken_permutation(tmp_path, graph, solutions):

    path = export_submission(
        solutions, problem="small-graph", output_path=tmp_path / "out.json"
    )

    data = json.loads(path.read_text(encoding="utf-8"))
    vector = data[0]["decisionVector"][0]
    vector[0] = vector[1]   # duplicate vertex
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(ValueError):
        validate_submission(graph, path, "small-graph")
