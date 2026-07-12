from __future__ import annotations

import argparse
import asyncio

from proofmesh.core.security import hash_password
from proofmesh.db.session import AsyncSessionLocal
from proofmesh.models.domain import User
from proofmesh.models.enums import UserRole
from sqlalchemy import select


async def create(email: str, password: str, full_name: str) -> None:
    async with AsyncSessionLocal() as db:
        existing = await db.scalar(select(User).where(User.email == email.lower()))
        if existing:
            existing.role = UserRole.ADMIN
            existing.is_active = True
            existing.password_hash = hash_password(password)
        else:
            db.add(
                User(
                    email=email.lower(),
                    full_name=full_name,
                    password_hash=hash_password(password),
                    role=UserRole.ADMIN,
                )
            )
        await db.commit()
    print(f"Administrator ready: {email.lower()}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--full-name", default="Vansh Oberoi")
    args = parser.parse_args()
    asyncio.run(create(args.email, args.password, args.full_name))


if __name__ == "__main__":
    main()
