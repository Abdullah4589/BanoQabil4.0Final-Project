# routers/results.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any
from database import get_db
from models import Question, Result

router = APIRouter(prefix="/results", tags=["results"])

class AnswerItem(BaseModel):
    question_id: int
    answer: str    # option text selected by user

@router.post("/submit")
def submit_answers(answers: List[AnswerItem], db: Session = Depends(get_db)):
    """
    Expects JSON body: [{"question_id": 1, "answer": "Paris"}, ...]
    Returns: total_questions, correct_answers, wrong_answers, percentage, details
    """
    if not isinstance(answers, list) or len(answers) == 0:
        raise HTTPException(status_code=400, detail="Provide a non-empty list of answers")

    total = len(answers)
    correct_count = 0
    details: List[Dict[str, Any]] = []

    for item in answers:
        q = db.query(Question).filter(Question.id == item.question_id).first()
        your = (item.answer or "").strip()
        if not q:
            details.append({
                "question_id": item.question_id,
                "your_answer": your,
                "correct_answer": None,
                "is_correct": False
            })
            continue

        options = [q.option_a, q.option_b, q.option_c, q.option_d]
        ca = (q.correct_answer or "").strip()
        if ca.upper() in ("A", "B", "C", "D"):
            idx = {"A": 0, "B": 1, "C": 2, "D": 3}[ca.upper()]
            correct_text = options[idx]
        else:
            correct_text = ca

        is_correct = (your.strip() == (correct_text or "").strip())
        if is_correct:
            correct_count += 1

        details.append({
            "question_id": q.id,
            "your_answer": your,
            "correct_answer": correct_text,
            "is_correct": is_correct
        })

    wrong = total - correct_count
    percentage = round((correct_count / total) * 100, 2) if total > 0 else 0.0

    # Try to store result (if your Result model has total_questions column)
    try:
        db_result = Result(user_id=None, score=correct_count, total_questions=total)
        db.add(db_result)
        db.commit()
    except Exception:
        db.rollback()  # don't crash if DB schema mismatch; still return scoreboard

    return {
        "total_questions": total,
        "correct_answers": correct_count,
        "wrong_answers": wrong,
        "percentage": percentage,
        "details": details
    }
