from pydantic import BaseModel

class QuestionBase(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str

class QuestionCreate(QuestionBase):
    pass

class QuestionOut(QuestionBase):
    id: int
    class Config:
        orm_mode = True

class AnswerSubmit(BaseModel):
    question_id: int
    answer: str

class ScoreOut(BaseModel):
    total_questions: int
    correct_answers: int
    wrong_answers: int
    percentage: float
