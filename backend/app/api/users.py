from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import select

from app import services as s
from app.core.security import DB, Actor, require_admin
from app.models import User
from app.schemas import AdminCreate, AdminEdit, UserOut

router = APIRouter()


@router.get("/users", response_model=list[UserOut])
def users(db: DB, actor: Actor):
    require_admin(actor)
    return db.scalars(select(User).order_by(User.email)).all()


@router.post("/users", response_model=UserOut)
def create(data: AdminCreate, db: DB, actor: Actor):
    return s.create_user(db, data, actor)


@router.get("/users/{id}", response_model=UserOut)
def user(id: UUID, db: DB, actor: Actor):
    require_admin(actor)
    return s.get(db, User, id)


@router.put("/users/{id}", response_model=UserOut)
def edit(id: UUID, data: AdminEdit, db: DB, actor: Actor):
    return s.change_user(db, actor, id, data)


@router.delete("/users/{id}", response_model=UserOut)
def deactivate(id: UUID, db: DB, actor: Actor):
    return s.change_user(db, actor, id)
