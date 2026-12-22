from fastapi import APIRouter

from app import services as s
from app.core.security import DB, Actor, login
from app.schemas import Login, Profile, Signup, Token, UserOut

router = APIRouter()


@router.post("/auth/register", response_model=UserOut)
def signup(data: Signup, db: DB):
    return s.create_user(db, data)


@router.post("/auth/login", response_model=Token)
def authenticate(data: Login, db: DB):
    return login(db, data)


@router.get("/auth/me", response_model=UserOut)
def me(actor: Actor):
    return actor


@router.put("/auth/me", response_model=UserOut)
def profile(data: Profile, db: DB, actor: Actor):
    return s.change_user(db, actor, actor.id, data, profile=True)
