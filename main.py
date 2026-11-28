from contextlib import asynccontextmanager
import os

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import Base, SessionLocal, engine
from routers import quiz, results, users
from seed_data import ensure_schema_and_seed

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_schema_and_seed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="QuizQuest — Adventure Trivia for Kids & Teens (Ages 5–16)",
    version="2.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

app.include_router(quiz.router)
app.include_router(results.router)
app.include_router(users.router)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/quiz", response_class=HTMLResponse)
def quiz_route(request: Request):
    return templates.TemplateResponse(request, "index.html")
