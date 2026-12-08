import json
from pathlib import Path

from src.graph import load_graph
from src.elimination import WIDTH_LIMIT
from src.evaluation import evaluate_solution
from src.hypervolume import calculate_hypervolume


def validate_submission(graph, file_path, problem):

    with open(file_path, "r", encoding="utf-8") as file:
        submission = json.load(file)

    if not isinstance(submission, list) or len(submission) != 1:
        raise ValueError("Invalid submission structure")

    data = submission[0]

    if data["challenge"] != "spoc-3-torso-decompositions":
        raise ValueError("Invalid challenge ID")

    if data["problem"] != problem:
        raise ValueError("Invalid problem ID")

    vectors = data["decisionVector"]

    if not 1 <= len(vectors) <= 20:
        raise ValueError("Invalid number of decision vectors")

    n = graph.number_of_nodes()
    results = []

    for index, vector in enumerate(vectors, start=1):

        if len(vector) != n + 1:
            raise ValueError("Invalid vector length")

        if not all(type(value) is int for value in vector):
            raise ValueError("Decision vector must contain integers")

        permutation = vector[:-1]
        t = vector[-1]

        size, width, full_width = evaluate_solution(
            graph, permutation, t
        )

        if full_width > WIDTH_LIMIT:
            raise ValueError("Full width exceeds 500")

        results.append({
            "torso_size": size,
            "torso_width": width
        })

        print(
            "Vector:", index,
            "| Size:", size,
            "| Width:", width,
            "| Full Width:", full_width,
            "| VALID"
        )

    hv = calculate_hypervolume(results, reference_width=n)

    print("\n--- VALIDATION SUMMARY ---")
    print("Decision vectors:", len(vectors))
    print("Vector length:", n + 1)
    print("Hypervolume:", hv)
    print("Submission is VALID")

    return results


if __name__ == "__main__":

    import sys

    problems = {
        "easy": "small-graph",
        "medium": "medium-graph",
        "hard": "large-graph",
    }

    root = Path(__file__).resolve().parent.parent

    # python -m src.validation [easy|medium|hard ...]  (default: all three)
    for instance in sys.argv[1:] or problems:

        print(f"\n=== {instance.upper()} ({problems[instance]}) ===")

        G = load_graph(
            root / "data" / "esa_instances" / f"{instance}.gr"
        )

        validate_submission(
            G,
            root / "results" / f"{instance}_submission.json",
            problems[instance]
        )