from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import database
from app.models import User

DB = Annotated[Session, Depends(database, scope="function")]
hasher = PasswordHasher()
dummy = hasher.hash("unused")
secret = settings.jwt_secret.get_secret_value()


def login(db: Session, data):
    user = db.scalar(select(User).filter_by(email=data.email.lower()))
    try:
        hasher.verify(user.password_hash if user else dummy, data.password)
    except VerificationError:
        raise HTTPException(401, "Invalid credentials")
    if not user or not user.active:
        raise HTTPException(401, "Invalid credentials")
    expiry = datetime.now(UTC) + timedelta(hours=1)
    return {
        "access_token": jwt.encode(
            {"sub": str(user.id), "exp": expiry}, secret, algorithm="HS256"
        ),
        "expires_at": expiry,
    }


def current(
    request: Request,
    db: DB,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
) -> User:
    try:
        claims = jwt.decode(
            credentials.credentials,
            secret,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
        user = db.get(User, UUID(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(401, "Invalid or expired token")
    if not user or not user.active:
        raise HTTPException(401, "Inactive or unknown account")
    request.state.user_id = str(user.id)
    return user


Actor = Annotated[User, Depends(current)]


def require_admin(user: User):
    if user.role != "ADMIN" or not user.active:
        raise HTTPException(403, "Administrator required")
