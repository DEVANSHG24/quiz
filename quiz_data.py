"""Everything that reads or writes a file: questions in, attempts out, stats."""
import csv
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

FOLDER = Path(__file__).parent
QUESTIONS_FILE = FOLDER / "questions.csv"
ATTEMPTS_FILE = FOLDER / "attempts.csv"
RESPONSES_FILE = FOLDER / "responses.csv"


def load_questions(path=QUESTIONS_FILE):
    """Read the question table and check that every answer is a real option."""
    questions = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["options"] = row["options"].split("|")
            if row["answer"] not in row["options"]:
                raise ValueError(f"Question {row['id']}: the answer is not one of the options.")
            questions.append(row)
    return questions


def pick_questions(questions, how_many, category="All"):
    """Return how_many different random questions, from one category or all."""
    pool = [q for q in questions if category in ("All", q["category"])]
    return random.sample(pool, how_many)


def append_rows(path, rows):
    """Add rows to a CSV file, writing the header only when the file is new."""
    pd.DataFrame(rows).to_csv(path, mode="a", header=not path.exists(), index=False)


def save_attempt(quiz, attempts_file=ATTEMPTS_FILE, responses_file=RESPONSES_FILE):
    """Save one finished quiz: one row per attempt, one row per question."""
    attempt_id = uuid.uuid4().hex[:8]
    taken_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    append_rows(attempts_file, [{"attempt_id": attempt_id, "taken_at": taken_at, **quiz.score()}])
    append_rows(responses_file, [
        {
            "attempt_id": attempt_id,
            "question_id": q["id"],
            "response": q["response"],
            "result": quiz.result_of(q),
        }
        for q in quiz.questions
    ])
    return attempt_id


def load_attempts(path=ATTEMPTS_FILE):
    """Return all saved attempts, or an empty table if there are none yet."""
    return pd.read_csv(path, dtype={"attempt_id": str}) if path.exists() else pd.DataFrame()


def question_stats(questions, path=RESPONSES_FILE):
    """For each question: how often it was answered, and how often wrongly."""
    if not path.exists():
        return pd.DataFrame()
    responses = pd.read_csv(path, dtype=str)
    answered = responses[responses["result"] != "skipped"]
    stats = answered.groupby("question_id")["result"].agg(
        times_answered="count",
        percent_wrong=lambda results: round(100 * (results == "wrong").mean(), 1),
    ).reset_index()
    names = pd.DataFrame(questions)[["id", "category", "question"]]
    stats = stats.merge(names, left_on="question_id", right_on="id")
    stats = stats[["question", "category", "times_answered", "percent_wrong"]]
    return stats.sort_values(["percent_wrong", "times_answered"], ascending=False)
