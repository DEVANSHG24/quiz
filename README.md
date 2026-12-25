# Quiz App

A quiz you can take in the browser or in the terminal. Every attempt is saved, and a stats page shows how people score and which questions they get wrong most.

## Features

- Multiple-choice and True/False questions, picked at random with no repeats
- Negative marking: +2 correct, −1 wrong, 0 skipped
- Question bar showing what is answered, skipped or marked for review; click a number to jump to it
- Change or clear answers
- Results page with the correct answers
- Stats page: number of attempts, average score, hardest questions, CSV download

## Technologies

Python 3.10+, Streamlit, pandas, pytest

## Project structure

| File | Purpose |
| --- | --- |
| `questions.csv` | The questions. Edit this file to add your own |
| `class_quiz.py` | Quiz rules: answers, navigation, scoring |
| `quiz_data.py` | Reads questions, saves attempts, works out the stats |
| `app.py` | Web version (Streamlit) |
| `main.py` | Terminal version |
| `test_quiz.py` | Automated tests |

## Run it

```
pip install -r requirements.txt
streamlit run app.py      # web version
python main.py            # terminal version
```

To run the tests: `pip install pytest`, then `python -m pytest`.

## Add a question

Add a row to `questions.csv`. Separate the options with `|`, and make `answer` match one option exactly.

## Known limits

Attempts are saved to CSV files next to the app. On a free cloud host those files can be wiped when the app restarts, so a database would be the next step.
