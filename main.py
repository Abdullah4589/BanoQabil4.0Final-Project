from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from database import Base, engine
from routers import quiz, results
import os

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Quiz API")
templates = Jinja2Templates(directory="templates")

app.include_router(quiz.router)
app.include_router(results.router)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
