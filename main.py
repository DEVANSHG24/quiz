import quiz_data
from class_quiz import QuizFlow

MENU = """
 1. Give Response            6. Move to Question Number
 2. Mark For Review          7. Clear Response
 3. Unmark For Review        8. Clear All Responses
 4. Next Question            9. Show Questions Marked For Review
 5. Previous Question       10. Submit"""


def read_int(prompt, low, high):
    """Keep asking until the user types a whole number between low and high."""
    while True:
        raw = input(prompt).strip()
        if raw.isdecimal() and low <= int(raw) <= high:
            return int(raw)
        print(f"Enter a number between {low} and {high}.")


def confirm(prompt):
    """Return True for 'y', False for 'n', and re-ask on anything else."""
    while True:
        ans = input(prompt + " (y/n): ").strip().lower()
        if ans in ("y", "n"):
            return ans == "y"
        print("Enter y or n.")


def main():
    questions = quiz_data.load_questions()
    how_many = read_int(f"How many questions (1-{len(questions)})? ", 1, len(questions))
    quiz = QuizFlow(quiz_data.pick_questions(questions, how_many))

    while True:
        q, n = quiz.current, quiz.q_current
        print(MENU)
        print(f"\nQuestion {n} of {quiz.q_num}: {q['question']}")
        for i, option in enumerate(q["options"], start=1):
            print(f"   {i}) {option}")
        print("Your response:", q["response"] or "Not answered")

        match read_int("Menu choice: ", 1, 10):
            case 1:
                pick = read_int("Option number: ", 1, len(q["options"]))
                quiz.set_response(q["options"][pick - 1])
                quiz.move_to(n + 1)
            case 2:
                quiz.set_marked(True)
            case 3:
                quiz.set_marked(False)
            case 4:
                if not quiz.move_to(n + 1):
                    print("This is the last question. Choose 10 to submit.")
            case 5:
                if not quiz.move_to(n - 1):
                    print("This is the first question.")
            case 6:
                quiz.move_to(read_int("Question number: ", 1, quiz.q_num))
            case 7:
                quiz.set_response(None)
            case 8:
                if confirm("Clear all responses?"):
                    quiz.clear_all_responses()
            case 9:
                print("Marked for review:", quiz.marked_for_review() or "None")
            case 10:
                if quiz.q_remaining and not confirm(f"{quiz.q_remaining} unanswered. Submit anyway?"):
                    continue
                break

    result = quiz.score()
    quiz_data.save_attempt(quiz)
    print(f"\nCorrect {result['correct']}, wrong {result['wrong']}, skipped {result['skipped']}")
    print(f"Total score: {result['score']} out of {result['max_score']}")


if __name__ == "__main__":
    main()
