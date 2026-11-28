from datetime import date
import hashlib
import json
import random
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Question, User
from schemas import QuestionCreate
from seed_data import BADGE_CATALOG, CATEGORIES

router = APIRouter(tags=["quiz"])


def resolve_correct_text(q: Question) -> str:
    options = [q.option_a, q.option_b, q.option_c, q.option_d]
    ca = (q.correct_answer or "").strip()
    if ca.upper() in ("A", "B", "C", "D"):
        idx = {"A": 0, "B": 1, "C": 2, "D": 3}[ca.upper()]
        return options[idx]
    return ca


def question_to_payload(q: Question, shuffle_options: bool = False, rng: Optional[random.Random] = None):
    options = [q.option_a, q.option_b, q.option_c, q.option_d]
    correct_text = resolve_correct_text(q)
    if shuffle_options:
        r = rng or random
        options = options[:]
        r.shuffle(options)
    return {
        "id": q.id,
        "question": q.question_text,
        "question_text": q.question_text,
        "options": options,
        "option_a": options[0],
        "option_b": options[1],
        "option_c": options[2],
        "option_d": options[3],
        "answer": correct_text,
        "category": q.category or "world",
        "age_group": q.age_group or "9-12",
        "difficulty": q.difficulty or "medium",
        "hint": q.hint or "Eliminate two unlikely options first!",
        "fun_fact": q.fun_fact or "Great curiosity unlocks super brainpower!",
        "author": q.author or "QuizQuest",
    }


@router.get("/questions")
def get_questions(
    count: int = 10,
    category: Optional[str] = None,
    age_group: Optional[str] = None,
    shuffle_options: bool = True,
    db: Session = Depends(get_db),
):
    count = max(1, min(count, 50))
    all_q = db.query(Question).all()
    if not all_q:
        return []

    cat_filter = (category or "").strip().lower()
    age_filter = (age_group or "").strip()

    has_cat = bool(cat_filter and cat_filter not in ("all", "mix"))
    has_age = bool(age_filter and age_filter != "all")

    primary = [
        q
        for q in all_q
        if (not has_cat or (q.category or "").lower() == cat_filter)
        and (not has_age or (q.age_group or "") == age_filter)
    ]

    selected = random.sample(primary, min(count, len(primary)))
    chosen_ids = {q.id for q in selected}

    # If user requested more questions than exist in exact (category + age_group), top up smartly
    if len(selected) < count and has_cat:
        same_cat = [q for q in all_q if (q.category or "").lower() == cat_filter and q.id not in chosen_ids]
        extra = random.sample(same_cat, min(count - len(selected), len(same_cat)))
        selected.extend(extra)
        chosen_ids.update(q.id for q in extra)

    if len(selected) < count and has_age:
        same_age = [q for q in all_q if (q.age_group or "") == age_filter and q.id not in chosen_ids]
        extra = random.sample(same_age, min(count - len(selected), len(same_age)))
        selected.extend(extra)
        chosen_ids.update(q.id for q in extra)

    if len(selected) < count:
        remaining = [q for q in all_q if q.id not in chosen_ids]
        extra = random.sample(remaining, min(count - len(selected), len(remaining)))
        selected.extend(extra)

    return [question_to_payload(q, shuffle_options=shuffle_options) for q in selected]


@router.get("/quiz/random")
def get_quiz_random(
    count: int = 10,
    category: Optional[str] = None,
    age_group: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return get_questions(count=count, category=category, age_group=age_group, db=db)


@router.get("/api/categories")
def list_categories(db: Session = Depends(get_db)):
    all_q = db.query(Question).all()
    total = len(all_q)
    by_cat = {}
    by_age = {"5-8": 0, "9-12": 0, "13-16": 0}

    for q in all_q:
        c = (q.category or "world").lower()
        by_cat[c] = by_cat.get(c, 0) + 1
        ag = q.age_group or "9-12"
        by_age[ag] = by_age.get(ag, 0) + 1

    enriched = []
    for cat in CATEGORIES:
        cid = cat["id"]
        enriched.append(
            {
                **cat,
                "count": total if cid == "mix" else by_cat.get(cid, 0),
            }
        )

    return {
        "categories": enriched,
        "age_counts": by_age,
        "total_questions": total,
        "badges": BADGE_CATALOG,
    }


@router.get("/api/daily")
def get_daily_challenge(age_group: str = "9-12", db: Session = Depends(get_db)):
    today_str = date.today().isoformat()
    seed_bytes = hashlib.sha256(f"{today_str}:{age_group}".encode("utf-8")).digest()
    seed_int = int.from_bytes(seed_bytes[:8], "big")
    rng = random.Random(seed_int)

    pool = db.query(Question).filter(Question.age_group == age_group).order_by(Question.id).all()
    if len(pool) < 5:
        pool = db.query(Question).order_by(Question.id).all()

    chosen = rng.sample(pool, min(5, len(pool)))
    return {
        "date": today_str,
        "age_group": age_group,
        "questions": [question_to_payload(q, shuffle_options=True, rng=rng) for q in chosen],
    }


@router.post("/api/questions")
def create_custom_question(payload: QuestionCreate, db: Session = Depends(get_db)):
    valid_categories = {c["id"] for c in CATEGORIES if c["id"] != "mix"}
    cat = payload.category.strip().lower()
    if cat not in valid_categories:
        cat = "science"

    age = payload.age_group.strip()
    if age not in ("5-8", "9-12", "13-16"):
        age = "9-12"

    ca = payload.correct_answer.strip().upper()
    options_raw = [
        payload.option_a.strip(),
        payload.option_b.strip(),
        payload.option_c.strip(),
        payload.option_d.strip(),
    ]
    if len(set(o.lower() for o in options_raw)) < 4:
        raise HTTPException(status_code=400, detail="Please make all four answer options unique!")

    if ca not in ("A", "B", "C", "D"):
        # Check if matches option text
        matched_idx = next((i for i, opt in enumerate(options_raw) if opt.lower() == payload.correct_answer.strip().lower()), None)
        if matched_idx is None:
            raise HTTPException(status_code=400, detail="Correct answer must be A, B, C, or D.")
        ca = ["A", "B", "C", "D"][matched_idx]

    diff_map = {"5-8": "easy", "9-12": "medium", "13-16": "hard"}
    author_name = (payload.author or "Explorer").strip()[:24] or "Explorer"

    new_q = Question(
        question_text=payload.question_text.strip(),
        option_a=options_raw[0],
        option_b=options_raw[1],
        option_c=options_raw[2],
        option_d=options_raw[3],
        correct_answer=ca,
        category=cat,
        age_group=age,
        difficulty=payload.difficulty if payload.difficulty in ("easy", "medium", "hard") else diff_map[age],
        hint=(payload.hint or "Think carefully and rule out two choices!").strip(),
        fun_fact=(payload.fun_fact or f"Created by {author_name} in the QuizQuest Workshop!").strip(),
        author=author_name,
    )
    db.add(new_q)

    # Reward author if registered
    unlocked_badge = None
    user = db.query(User).filter(User.username == author_name).first()
    if user:
        user.xp = (user.xp or 0) + 50
        user.coins = (user.coins or 0) + 25
        try:
            badges = json.loads(user.badges or "[]")
        except Exception:
            badges = []
        if "quiz_maker" not in badges:
            badges.append("quiz_maker")
            user.badges = json.dumps(badges)
            unlocked_badge = "quiz_maker"

    db.commit()
    db.refresh(new_q)

    return {
        "message": "Awesome! Your question has been added to QuizQuest!",
        "question": question_to_payload(new_q),
        "unlocked_badge": unlocked_badge,
        "bonus_xp": 50,
        "bonus_coins": 25,
    }
