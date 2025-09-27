# routers/quiz.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Question
import random

router = APIRouter(tags=["quiz"])

def _question_to_payload(q: Question):
    options = [q.option_a, q.option_b, q.option_c, q.option_d]
    # Determine correct option text: if stored as "A"/"B"/... map to actual option text
    ca = (q.correct_answer or "").strip()
    if ca.upper() in ("A", "B", "C", "D"):
        idx = {"A": 0, "B": 1, "C": 2, "D": 3}[ca.upper()]
        correct_text = options[idx]
    else:
        # assume stored as the option text
        correct_text = ca
    return {
        "id": q.id,
        "question": q.question_text,
        "options": options,
        "answer": correct_text
    }

@router.get("/questions")
def get_questions(count: int = 10, db: Session = Depends(get_db)):
    """
    Returns up to `count` questions in this format:
    [{ "id": ..., "question": "...", "options": ["a","b","c","d"], "answer": "<correct option text>" }, ...]
    The front-end uses `question`, `options`, and `answer` (for comparing).
    """
    all_q = db.query(Question).all()
    if not all_q:
        return []  # Ideally your main.py already pre-populates sample questions
    selected = random.sample(all_q, min(count, len(all_q)))
    return [ _question_to_payload(q) for q in selected ]

# keep older route for compatibility if you used /quiz/random elsewhere
@router.get("/quiz/random")
def get_quiz_random(count: int = 10, db: Session = Depends(get_db)):
    return get_questions(count=count, db=db)
