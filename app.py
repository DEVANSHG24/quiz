import streamlit as st

import quiz_data
from class_quiz import QuizFlow

st.set_page_config(page_title="Quiz App", page_icon="📝")
questions = quiz_data.load_questions()
state = st.session_state
STATUS_ICONS = {"answered": "✅", "skipped": "➖", "new": "⬜"}


def start_quiz(how_many, category):
    state.quiz = QuizFlow(quiz_data.pick_questions(questions, how_many, category))
    state.run = state.get("run", 0) + 1
    state.saved = False


def submit_quiz():
    if not state.saved:
        quiz_data.save_attempt(state.quiz)
        state.saved = True


def leave_quiz():
    del state.quiz


def start_page():
    st.title("Quiz App")
    st.write("+2 for a correct answer, −1 for a wrong one, 0 for a skipped one.")
    category = st.selectbox("Category", ["All"] + sorted({q["category"] for q in questions}))
    available = sum(1 for q in questions if category in ("All", q["category"]))
    how_many = st.slider("Number of questions", 1, available, min(5, available))
    st.button("Start quiz", type="primary", on_click=start_quiz, args=(how_many, category))


def question_bar(quiz):
    with st.container(horizontal=True, gap="small"):
        for number, q in enumerate(quiz.questions, start=1):
            label = f"{number} {STATUS_ICONS[quiz.status_of(q)]}"
            if q["marked"]:
                label += "🚩"
            st.button(
                label,
                key=f"jump_{state.run}_{number}",
                type="primary" if number == quiz.q_current else "secondary",
                on_click=quiz.move_to,
                args=(number,),
            )
    st.caption("✅ answered · ➖ skipped · ⬜ not seen yet · 🚩 marked for review")


def question_page(quiz):
    q, n = quiz.current, quiz.q_current
    st.progress(quiz.q_attempted / quiz.q_num, f"{quiz.q_attempted} of {quiz.q_num} answered")
    question_bar(quiz)
    st.subheader(f"Question {n} of {quiz.q_num}")

    answer_key = f"answer_{state.run}_{n}"
    mark_key = f"mark_{state.run}_{n}"
    state.setdefault(answer_key, q["response"])
    state.setdefault(mark_key, q["marked"])

    def save_answer():
        quiz.set_response(state[answer_key])

    def clear_answer():
        state[answer_key] = None
        quiz.set_response(None)

    def save_mark():
        quiz.set_marked(state[mark_key])

    st.radio(q["question"], q["options"], index=None, key=answer_key, on_change=save_answer)
    st.checkbox("Mark for review", key=mark_key, on_change=save_mark)

    back, forward, clear = st.columns(3)
    back.button("Previous", disabled=n == 1, on_click=quiz.move_to, args=(n - 1,))
    forward.button("Next", disabled=n == quiz.q_num, on_click=quiz.move_to, args=(n + 1,))
    clear.button("Clear answer", disabled=q["response"] is None, on_click=clear_answer)

    if quiz.q_remaining:
        st.caption(f"{quiz.q_remaining} not answered yet. Skipped questions score 0.")
    st.button("Submit quiz", type="primary", on_click=submit_quiz)


def result_page(quiz):
    result = quiz.score()
    st.title(f"You scored {result['score']} out of {result['max_score']}")
    for column, name in zip(st.columns(3), ["correct", "wrong", "skipped"]):
        column.metric(name.capitalize(), result[name])
    for q in quiz.questions:
        icon = {"correct": "✅", "wrong": "❌", "skipped": "➖"}[quiz.result_of(q)]
        with st.expander(f"{icon} {q['question']}"):
            st.write("Your answer:", q["response"] or "Skipped")
            st.write("Correct answer:", q["answer"])
    st.button("Take another quiz", type="primary", on_click=leave_quiz)


def stats_page():
    st.title("Quiz stats")
    attempts = quiz_data.load_attempts()
    if attempts.empty:
        st.info("No attempts yet. Take a quiz first.")
        return
    left, right = st.columns(2)
    left.metric("Attempts", len(attempts))
    right.metric("Average score", f"{attempts['percent'].mean():.0f}%")
    st.subheader("Score of each attempt (%)")
    attempts.insert(0, "attempt", range(1, len(attempts) + 1))
    st.bar_chart(attempts, x="attempt", y="percent", x_label="Attempt", y_label="Score (%)")
    st.subheader("Questions people get wrong most")
    st.dataframe(quiz_data.question_stats(questions), hide_index=True)
    st.download_button("Download attempts (CSV)", attempts.to_csv(index=False), "attempts.csv")


if st.sidebar.radio("Go to", ["Quiz", "Stats"]) == "Stats":
    stats_page()
elif "quiz" not in state:
    start_page()
elif state.saved:
    result_page(state.quiz)
else:
    question_page(state.quiz)
