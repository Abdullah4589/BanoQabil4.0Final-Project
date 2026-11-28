from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from database import Base


def _utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=True)
    avatar = Column(String, default="🦊")
    age_group = Column(String, default="9-12")
    xp = Column(Integer, default=0)
    coins = Column(Integer, default=50)
    best_streak = Column(Integer, default=0)
    games_played = Column(Integer, default=0)
    badges = Column(String, default="[]")
    created_at = Column(DateTime, default=_utc_now)


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(String, nullable=False)
    option_a = Column(String, nullable=False)
    option_b = Column(String, nullable=False)
    option_c = Column(String, nullable=False)
    option_d = Column(String, nullable=False)
    correct_answer = Column(String, nullable=False)
    category = Column(String, default="world", index=True)
    age_group = Column(String, default="9-12", index=True)
    difficulty = Column(String, default="medium")
    hint = Column(String, default="Think carefully and eliminate choices that seem unlikely!")
    fun_fact = Column(String, default="Every question you explore makes your brain stronger!")
    author = Column(String, default="QuizQuest")


class Result(Base):
    __tablename__ = "results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    player_name = Column(String, default="Explorer")
    player_avatar = Column(String, default="🦊")
    age_group = Column(String, default="9-12")
    category = Column(String, default="mix")
    mode = Column(String, default="classic")
    score = Column(Integer, default=0)
    total_questions = Column(Integer, default=10)
    xp_earned = Column(Integer, default=0)
    max_streak = Column(Integer, default=0)
    time_taken_sec = Column(Integer, default=0)
    created_at = Column(DateTime, default=_utc_now)
