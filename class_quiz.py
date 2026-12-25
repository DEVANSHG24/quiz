class QuizFlow:
    """The rules of one quiz attempt. It never prints, so any screen can use it."""

    MARKS_CORRECT = 2
    MARKS_WRONG = -1  # negative marking

    def __init__(self, questions):
        self.questions = [{**q, "response": None, "marked": False, "seen": False} for q in questions]
        self.q_num = len(self.questions)
        self.q_current = 1  # 1-based, for display

    @property
    def current(self):
        return self.questions[self.q_current - 1]

    @property
    def q_attempted(self):
        return sum(1 for q in self.questions if q["response"] is not None)

    @property
    def q_remaining(self):
        return self.q_num - self.q_attempted

    def set_response(self, response):
        if response is not None and response not in self.current["options"]:
            raise ValueError(f"{response!r} is not an option for this question.")
        self.current["response"] = response

    def clear_all_responses(self):
        for q in self.questions:
            q["response"] = None

    def set_marked(self, marked):
        self.current["marked"] = marked

    def marked_for_review(self):
        return [i for i, q in enumerate(self.questions, start=1) if q["marked"]]

    def move_to(self, num):
        """Go to question num. Return False if there is no such question."""
        if 1 <= num <= self.q_num:
            self.current["seen"] = True  # the question we are leaving
            self.q_current = num
            return True
        return False

    @staticmethod
    def status_of(q):
        """For the question bar: answered, skipped (seen but left empty) or new."""
        if q["response"] is not None:
            return "answered"
        return "skipped" if q["seen"] else "new"

    @staticmethod
    def result_of(q):
        if q["response"] is None:
            return "skipped"
        return "correct" if q["response"] == q["answer"] else "wrong"

    def score(self):
        results = [self.result_of(q) for q in self.questions]
        correct = results.count("correct")
        wrong = results.count("wrong")
        score = correct * self.MARKS_CORRECT + wrong * self.MARKS_WRONG
        max_score = self.q_num * self.MARKS_CORRECT
        return {
            "questions": self.q_num,
            "correct": correct,
            "wrong": wrong,
            "skipped": results.count("skipped"),
            "score": score,
            "max_score": max_score,
            "percent": round(100 * score / max_score, 1),
        }
