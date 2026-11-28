from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=24)
    password: Optional[str] = Field(default="", max_length=64)
    avatar: Optional[str] = "🦊"
    age_group: Optional[str] = "9-12"


class UserLogin(BaseModel):
    username: str
    password: Optional[str] = ""


class ProfileSyncRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=24)
    avatar: str = "🦊"
    age_group: str = "9-12"
    pin: Optional[str] = ""


class QuestionBase(BaseModel):
    question_text: str = Field(..., min_length=5, max_length=300)
    option_a: str = Field(..., min_length=1, max_length=120)
    option_b: str = Field(..., min_length=1, max_length=120)
    option_c: str = Field(..., min_length=1, max_length=120)
    option_d: str = Field(..., min_length=1, max_length=120)
    correct_answer: str = Field(..., description="A, B, C, D or exact option text")
    category: str = "science"
    age_group: str = "9-12"
    difficulty: str = "medium"
    hint: Optional[str] = "Read all four options carefully and rule out two!"
    fun_fact: Optional[str] = "Awesome job learning something new today!"
    author: Optional[str] = "Explorer"


class QuestionCreate(QuestionBase):
    pass


class QuestionOut(QuestionBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class AnswerSubmit(BaseModel):
    question_id: int
    answer: str


class RichQuizSubmit(BaseModel):
    player_name: str = "Explorer"
    player_avatar: str = "🦊"
    age_group: str = "9-12"
    category: str = "mix"
    mode: str = "classic"
    max_streak: int = 0
    time_taken_sec: int = 0
    coins_spent: int = 0
    answers: List[AnswerSubmit]


class ScoreOut(BaseModel):
    total_questions: int
    correct_answers: int
    wrong_answers: int
    percentage: float
