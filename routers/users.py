import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import create_access_token, hash_password, verify_password
from database import get_db
from models import User
from routers.results import compute_level_info
from schemas import ProfileSyncRequest, UserCreate, UserLogin

router = APIRouter(tags=["Users"])


def _serialize_user(user: User):
    try:
        badges = json.loads(user.badges or "[]")
    except Exception:
        badges = []
    lvl = compute_level_info(user.xp or 0)
    return {
        "id": user.id,
        "username": user.username,
        "avatar": user.avatar or "🦊",
        "age_group": user.age_group or "9-12",
        "coins": user.coins if user.coins is not None else 50,
        "best_streak": user.best_streak or 0,
        "games_played": user.games_played or 0,
        "badges": badges,
        "has_pin": bool(user.password),
        **lvl,
    }


@router.post("/users/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    clean_name = user.username.strip()
    if db.query(User).filter(User.username == clean_name).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    hashed = hash_password(user.password) if user.password else None
    new_user = User(
        username=clean_name,
        password=hashed,
        avatar=user.avatar or "🦊",
        age_group=user.age_group or "9-12",
        xp=0,
        coins=50,
        badges="[]",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully", "profile": _serialize_user(new_user)}


@router.post("/users/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username.strip()).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="Explorer not found")
    if db_user.password and not verify_password(user.password or "", db_user.password):
        raise HTTPException(status_code=400, detail="Invalid secret PIN / password")
    token = create_access_token({"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer", "profile": _serialize_user(db_user)}


@router.post("/api/profile/sync")
def sync_kid_profile(payload: ProfileSyncRequest, db: Session = Depends(get_db)):
    clean_name = payload.username.strip()
    if len(clean_name) < 2:
        raise HTTPException(status_code=400, detail="Nickname should be at least 2 letters!")

    age = payload.age_group if payload.age_group in ("5-8", "9-12", "13-16") else "9-12"
    pin_val = (payload.pin or "").strip()

    db_user = db.query(User).filter(User.username == clean_name).first()
    if not db_user:
        hashed = hash_password(pin_val) if pin_val else None
        db_user = User(
            username=clean_name,
            password=hashed,
            avatar=payload.avatar or "🦊",
            age_group=age,
            xp=0,
            coins=60,
            best_streak=0,
            games_played=0,
            badges="[]",
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"status": "created", "profile": _serialize_user(db_user)}

    # Existing explorer check
    if db_user.password:
        if not pin_val or not verify_password(pin_val, db_user.password):
            raise HTTPException(
                status_code=401,
                detail="This nickname is protected by a Secret PIN! Enter your PIN or pick a new nickname.",
            )
    elif pin_val:
        db_user.password = hash_password(pin_val)

    db_user.avatar = payload.avatar or db_user.avatar or "🦊"
    db_user.age_group = age
    db.commit()
    db.refresh(db_user)
    return {"status": "loaded", "profile": _serialize_user(db_user)}


@router.get("/api/profile/{username}")
def get_profile(username: str, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == username.strip()).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Explorer not found")
    return {"profile": _serialize_user(db_user)}
