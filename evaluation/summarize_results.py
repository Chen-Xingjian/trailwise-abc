"""Recalculate the published scores from saved grades. Run from any directory."""

import json
from pathlib import Path

OUTPUTS = Path(__file__).resolve().parents[1] / "outputs"
BLIND = OUTPUTS / "abc-control-blind-20261125"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def index_turns(rows):
    indexed = {(row["id"], row["turn"]): row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError("Duplicate case and turn in the recorded results.")
    return indexed


def summarize():
    cases = read_json(BLIND / "questions.json")
    questions = {
        (case["id"], turn): question
        for case in cases
        for turn, question in enumerate(case["turns"], 1)
    }
    final = {(case["id"], len(case["turns"])) for case in cases}
    opening = questions.keys() - final
    combined = {(case["id"], len(case["turns"])) for case in cases if case["domain"] == "Combined"}
    blind = index_turns(read_json(BLIND / "results.json"))
    replay = read_json(OUTPUTS / "abc-control-regression-replay.json")
    repaired = index_turns(replay["turns"])
    if questions.keys() != blind.keys() or questions.keys() != repaired.keys():
        raise ValueError("The saved results cover different questions or turns.")

    answers = [json.loads(line) for line in (BLIND / "first-answers.jsonl").read_text().splitlines()]
    expected = {(case, turn, arm) for case, turn in questions for arm in ("rag", "baseline")}
    actual = {(a["case"], a["turn"], a["mode"]) for a in answers}
    if actual != expected or len(answers) != len(expected):
        raise ValueError("Each blind-test turn requires one first answer per mode.")
    for answer in answers:
        key = (answer["case"], answer["turn"])
        if answer["attempt"] != 1 or answer["question"] != questions[key]:
            raise ValueError(f"First-answer record mismatch at {key}.")

    for key, row in repaired.items():
        if row["question"] != questions[key] or blind[key]["primary"] != (key in final):
            raise ValueError(f"Question or scoring turn mismatch at {key}.")
        if not row["answer_identical"] or not row["evidence_ids_and_hashes_identical"]:
            raise ValueError(f"Replay record lacks a match at {key}.")
        if any(value not in (0, 1, 2) for value in (row["score"], blind[key]["rag"], blind[key]["baseline"])):
            raise ValueError(f"Invalid grade at {key}.")

    for label, turns in (("Final turns", final), ("Combined final turns", combined), ("Opening turns", opening)):
        rag = sum(blind[k]["rag"] for k in turns)
        baseline = sum(blind[k]["baseline"] for k in turns)
        maximum = 2 * len(turns)
        print(f"Blind | {label}: with RAG {rag}/{maximum}, without RAG {baseline}/{maximum}")

    for label, turns, field in (("Final turns", final, "final_score"), ("Opening turns", opening, "opening_score")):
        score = sum(repaired[key]["score"] for key in turns)
        if score != replay[field]:
            raise ValueError(f"Replay total mismatch for {label}.")
        print(f"Known-case replay | {label}: with RAG {score}/{2 * len(turns)}")


if __name__ == "__main__":
    summarize()
