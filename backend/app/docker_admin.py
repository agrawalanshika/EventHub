"""Optional first administrator for container start-up.

Reads ADMIN_NAME, ADMIN_EMAIL and ADMIN_PASSWORD. Does nothing if they are unset
or an administrator already exists.
"""

import os

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import services as s
from app.db import engine
from app.models import User
from app.schemas import AdminCreate


def main():
    email, password = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
    if not email or not password:
        print("No ADMIN_EMAIL/ADMIN_PASSWORD set; skipping admin bootstrap.")
        return
    with Session(engine) as db, db.begin():
        if db.scalar(select(User).filter_by(active=True, role="ADMIN")):
            print("Administrator already exists.")
            return
        try:
            s.create_user(
                db,
                AdminCreate(
                    name=os.getenv("ADMIN_NAME", "Administrator"),
                    email=email,
                    password=password,
                    role="ADMIN",
                ),
                bootstrap=True,
            )
        except (HTTPException, ValidationError):
            raise SystemExit("Invalid ADMIN_* settings") from None
    print("Administrator created.")


if __name__ == "__main__":
    main()
