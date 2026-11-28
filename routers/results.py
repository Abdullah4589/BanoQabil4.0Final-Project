import json
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Question, Result, User
from routers.quiz import resolve_correct_text
from schemas import AnswerSubmit, RichQuizSubmit

router = APIRouter(tags=["results"])


def compute_level_info(xp: int) -> Dict[str, Any]:
    xp = max(0, xp or 0)
    level = (xp // 200) + 1
    xp_in_level = xp % 200
    ranks = [
        (1, "Curious Sprout 🌱"),
        (3, "Clever Fox 🦊"),
        (5, "Star Explorer 🚀"),
        (8, "Science Wizard 🧙"),
        (12, "Galaxy Champion 👑"),
    ]
    rank_title = ranks[0][1]
    for min_lvl, title in ranks:
        if level >= min_lvl:
            rank_title = title
    return {
        "level": level,
        "xp": xp,
        "xp_in_level": xp_in_level,
        "xp_for_next": 200,
        "rank_title": rank_title,
    }


def _grade_answers(answers: List[AnswerSubmit], db: Session):
    if not isinstance(answers, list) or len(answers) == 0:
        raise HTTPException(status_code=400, detail="Provide a non-empty list of answers")

    total = len(answers)
    correct_count = 0
    details: List[Dict[str, Any]] = []

    for item in answers:
        q = db.query(Question).filter(Question.id == item.question_id).first()
        your = (item.answer or "").strip()
        if not q:
            details.append(
                {
                    "question_id": item.question_id,
                    "question_text": "Unknown Question",
                    "your_answer": your,
                    "correct_answer": None,
                    "is_correct": False,
                    "fun_fact": "",
                }
            )
            continue

        options = [q.option_a, q.option_b, q.option_c, q.option_d]
        correct_text = resolve_correct_text(q)

        # Support both full option text and A/B/C/D letter submissions
        normalized_your = your
        if your.upper() in ("A", "B", "C", "D") and your not in options:
            idx = {"A": 0, "B": 1, "C": 2, "D": 3}[your.upper()]
            normalized_your = options[idx]

        is_correct = normalized_your.strip().lower() == (correct_text or "").strip().lower()
        if is_correct:
            correct_count += 1

        details.append(
            {
                "question_id": q.id,
                "question_text": q.question_text,
                "your_answer": normalized_your,
                "correct_answer": correct_text,
                "is_correct": is_correct,
                "fun_fact": q.fun_fact or "",
            }
        )

    wrong = total - correct_count
    percentage = round((correct_count / total) * 100, 1) if total > 0 else 0.0
    return total, correct_count, wrong, percentage, details


@router.post("/results/submit")
def submit_answers_legacy(answers: List[AnswerSubmit], db: Session = Depends(get_db)):
    total, correct_count, wrong, percentage, details = _grade_answers(answers, db)
    xp_earned = correct_count * 20

    db_result = Result(
        user_id=None,
        player_name="Explorer",
        player_avatar="🦊",
        score=correct_count,
        total_questions=total,
        xp_earned=xp_earned,
    )
    db.add(db_result)
    db.commit()

    return {
        "score": correct_count,
        "total_questions": total,
        "correct_answers": correct_count,
        "wrong_answers": wrong,
        "percentage": percentage,
        "details": details,
    }


@router.post("/api/submit")
def submit_rich_quiz(payload: RichQuizSubmit, db: Session = Depends(get_db)):
    total, correct_count, wrong, percentage, details = _grade_answers(payload.answers, db)

    # Compute stars (0-3)
    if percentage >= 90:
        stars = 3
    elif percentage >= 65:
        stars = 2
    elif percentage >= 35 or correct_count >= 1:
        stars = 1
    else:
        stars = 0

    # Age & mode multipliers
    age_mult = {"5-8": 1.0, "9-12": 1.15, "13-16": 1.3}.get(payload.age_group, 1.1)
    streak_bonus = max(0, payload.max_streak) * 5
    perfect_bonus = 40 if (total >= 5 and correct_count == total) else 0
    xp_earned = int(round((correct_count * 25 * age_mult) + streak_bonus + perfect_bonus))
    coins_earned = (correct_count * 5) + (15 if stars == 3 else 5 if stars == 2 else 0)

    clean_name = (payload.player_name or "Explorer").strip()[:24] or "Explorer"
    user = db.query(User).filter(User.username == clean_name).first()
    if not user and clean_name != "Explorer":
        user = User(
            username=clean_name,
            avatar=payload.player_avatar or "🦊",
            age_group=payload.age_group or "9-12",
            xp=0,
            coins=50,
            best_streak=0,
            games_played=0,
            badges="[]",
        )
        db.add(user)
        db.flush()

    new_badges: List[str] = []
    user_summary = None

    if user:
        user.avatar = payload.player_avatar or user.avatar or "🦊"
        user.age_group = payload.age_group or user.age_group or "9-12"
        user.xp = (user.xp or 0) + xp_earned
        user.coins = max(0, (user.coins or 0) - max(0, payload.coins_spent) + coins_earned)
        user.best_streak = max(user.best_streak or 0, payload.max_streak or 0)
        user.games_played = (user.games_played or 0) + 1

        try:
            owned_badges = json.loads(user.badges or "[]")
        except Exception:
            owned_badges = []

        def unlock(bid: str):
            if bid not in owned_badges:
                owned_badges.append(bid)
                new_badges.append(bid)

        unlock("first_quest")
        if total >= 5 and correct_count == total:
            unlock("perfect_score")
        if payload.max_streak >= 5:
            unlock("streak_5")
        if payload.max_streak >= 10:
            unlock("streak_10")
        if payload.mode == "blitz" and correct_count >= 6:
            unlock("blitz_hero")
        if payload.mode == "survival" and correct_count >= 8:
            unlock("survivor")
        if payload.mode == "daily":
            unlock("daily_star")
        if (user.games_played or 0) >= 5:
            unlock("veteran_5")

        user.badges = json.dumps(owned_badges)
        lvl = compute_level_info(user.xp)
        user_summary = {
            "username": user.username,
            "avatar": user.avatar,
            "age_group": user.age_group,
            "coins": user.coins,
            "best_streak": user.best_streak,
            "games_played": user.games_played,
            "badges": owned_badges,
            **lvl,
        }

    db_result = Result(
        user_id=user.id if user else None,
        player_name=clean_name,
        player_avatar=payload.player_avatar or "🦊",
        age_group=payload.age_group or "9-12",
        category=payload.category or "mix",
        mode=payload.mode or "classic",
        score=correct_count,
        total_questions=total,
        xp_earned=xp_earned,
        max_streak=payload.max_streak or 0,
        time_taken_sec=payload.time_taken_sec or 0,
    )
    db.add(db_result)
    db.commit()

    return {
        "total_questions": total,
        "correct_answers": correct_count,
        "wrong_answers": wrong,
        "percentage": percentage,
        "stars": stars,
        "xp_earned": xp_earned,
        "coins_earned": coins_earned,
        "new_badges": new_badges,
        "user_summary": user_summary,
        "details": details,
    }


@router.get("/api/leaderboard")
def get_leaderboard(
    age_group: Optional[str] = None,
    mode: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    q = db.query(Result).filter(Result.xp_earned > 0)
    if age_group and age_group != "all":
        q = q.filter(Result.age_group == age_group)
    if mode and mode != "all":
        q = q.filter(Result.mode == mode)

    rows = q.order_by(Result.xp_earned.desc(), Result.score.desc(), Result.id.desc()).limit(min(limit, 50)).all()
    entries = []
    for idx, r in enumerate(rows, start=1):
        pct = round((r.score / r.total_questions) * 100) if r.total_questions else 0
        entries.append(
            {
                "rank": idx,
                "player_name": r.player_name or "Explorer",
                "player_avatar": r.player_avatar or "🦊",
                "age_group": r.age_group or "9-12",
                "category": r.category or "mix",
                "mode": r.mode or "classic",
                "score": r.score,
                "total_questions": r.total_questions,
                "percentage": pct,
                "xp_earned": r.xp_earned or 0,
                "max_streak": r.max_streak or 0,
                "time_taken_sec": r.time_taken_sec or 0,
            }
        )
    return {"entries": entries}


@router.get("/api/stats")
def get_global_stats(db: Session = Depends(get_db)):
    total_questions = db.query(func.count(Question.id)).scalar() or 0
    community_questions = db.query(func.count(Question.id)).filter(Question.author != "QuizQuest").scalar() or 0
    quests_completed = db.query(func.count(Result.id)).scalar() or 0
    explorers_count = db.query(func.count(User.id)).scalar() or 0
    return {
        "total_questions": total_questions,
        "community_questions": community_questions,
        "quests_completed": quests_completed,
        "explorers_count": explorers_count,
    }
