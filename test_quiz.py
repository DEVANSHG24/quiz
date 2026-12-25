import pytest

import quiz_data
from class_quiz import QuizFlow

QUESTIONS = [
    {"id": "1", "category": "A", "question": "Q1", "options": ["True", "False"], "answer": "True"},
    {"id": "2", "category": "A", "question": "Q2", "options": ["True", "False"], "answer": "True"},
    {"id": "3", "category": "B", "question": "Q3", "options": ["x", "y", "z"], "answer": "z"},
]


def one_right_one_wrong_one_skipped():
    quiz = QuizFlow(QUESTIONS)
    quiz.set_response("True")
    quiz.move_to(2)
    quiz.set_response("False")
    return quiz


def test_scoring():
    result = one_right_one_wrong_one_skipped().score()
    assert (result["correct"], result["wrong"], result["skipped"]) == (1, 1, 1)
    assert (result["score"], result["max_score"]) == (1, 6)


def test_changing_an_answer_counts_once():
    quiz = QuizFlow(QUESTIONS)
    quiz.set_response("False")
    quiz.set_response("True")
    assert quiz.q_attempted == 1


def test_bad_moves_and_answers_are_refused():
    quiz = QuizFlow(QUESTIONS)
    assert not quiz.move_to(0) and not quiz.move_to(4)
    assert quiz.q_current == 1
    with pytest.raises(ValueError):
        quiz.set_response("Maybe")


def test_status_for_the_question_bar():
    quiz = QuizFlow(QUESTIONS)
    quiz.set_response("True")
    quiz.move_to(2)
    quiz.move_to(3)
    assert [quiz.status_of(q) for q in quiz.questions] == ["answered", "skipped", "new"]


def test_question_file_and_picking():
    questions = quiz_data.load_questions()
    picked = quiz_data.pick_questions(questions, 8, "Data")
    assert len({q["id"] for q in picked}) == 8
    assert all(q["category"] == "Data" for q in picked)


def test_save_and_stats(tmp_path):
    attempts, responses = tmp_path / "a.csv", tmp_path / "r.csv"
    for _ in range(2):
        quiz_data.save_attempt(one_right_one_wrong_one_skipped(), attempts, responses)
    assert len(quiz_data.load_attempts(attempts)) == 2
    stats = quiz_data.question_stats(QUESTIONS, responses).set_index("question")
    assert stats.loc["Q1", "percent_wrong"] == 0
    assert stats.loc["Q2", "percent_wrong"] == 100
    assert "Q3" not in stats.index  # skipped, so never answered
