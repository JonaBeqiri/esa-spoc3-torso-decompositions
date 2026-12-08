import json
from pathlib import Path


def export_submission(solutions, problem, output_path):

    if not 1 <= len(solutions) <= 20:
        raise ValueError("Expected 1 to 20 solutions")

    decision_vectors = []

    for solution in solutions:

        permutation = solution["permutation"]
        threshold = solution["threshold"]

        decision_vector = permutation + [threshold]

        decision_vectors.append(decision_vector)

    submission = [
        {
            "decisionVector": decision_vectors,
            "problem": problem,
            "challenge": "spoc-3-torso-decompositions"
        }
    ]

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(submission, file, indent=2)

    return output_path