from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app
from seed_data import ensure_schema_and_seed


def test_full_quizquest_flow(tmp_path):
    db_file = tmp_path / "test_quiz.db"
    test_engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    with TestingSessionLocal() as seed_db:
        ensure_schema_and_seed(seed_db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            res_home = client.get("/")
            assert res_home.status_code == 200
            assert "QuizQuest" in res_home.text
            assert "/static/audio.js" in res_home.text

            res_cats = client.get("/api/categories")
            assert res_cats.status_code == 200
            cat_data = res_cats.json()
            assert cat_data["total_questions"] >= 84
            assert cat_data["age_counts"]["5-8"] >= 25
            assert cat_data["age_counts"]["9-12"] >= 25
            assert cat_data["age_counts"]["13-16"] >= 25

            res_q = client.get("/questions?count=4&category=animals&age_group=5-8")
            assert res_q.status_code == 200
            qs = res_q.json()
            assert len(qs) == 4
            for q in qs:
                assert q["category"] == "animals"
                assert q["age_group"] == "5-8"
                assert q["answer"] in q["options"]

            d1 = client.get("/api/daily?age_group=9-12").json()
            d2 = client.get("/api/daily?age_group=9-12").json()
            assert len(d1["questions"]) == 5
            assert [q["id"] for q in d1["questions"]] == [q["id"] for q in d2["questions"]]

            sync = client.post(
                "/api/profile/sync",
                json={"username": "TestKid12", "avatar": "🦖", "age_group": "9-12"},
            )
            assert sync.status_code == 200

            answers = [{"question_id": q["id"], "answer": q["answer"]} for q in d1["questions"]]
            sub = client.post(
                "/api/submit",
                json={
                    "player_name": "TestKid12",
                    "player_avatar": "🦖",
                    "age_group": "9-12",
                    "category": "mix",
                    "mode": "daily",
                    "max_streak": 5,
                    "time_taken_sec": 35,
                    "answers": answers,
                },
            )
            assert sub.status_code == 200
            sub_data = sub.json()
            assert sub_data["correct_answers"] == 5
            assert sub_data["stars"] == 3
            assert "perfect_score" in sub_data["new_badges"]

            create_res = client.post(
                "/api/questions",
                json={
                    "question_text": "Which mammal sleeps holding hands so it does not float away?",
                    "option_a": "Sea Otter",
                    "option_b": "Polar Bear",
                    "option_c": "Blue Whale",
                    "option_d": "Manatee",
                    "correct_answer": "A",
                    "category": "animals",
                    "age_group": "5-8",
                    "author": "TestKid12",
                },
            )
            assert create_res.status_code == 200
            assert create_res.json()["unlocked_badge"] == "quiz_maker"

            leg = client.post("/results/submit", json=answers[:2])
            assert leg.status_code == 200
            assert leg.json()["correct_answers"] == 2
    finally:
        app.dependency_overrides.clear()
