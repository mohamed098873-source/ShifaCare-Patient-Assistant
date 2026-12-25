import asyncio

from app.db.base import Base
from app.db.session import engine

# Import all models so SQLAlchemy registers their tables
from app.db import models


async def create_tables():
    async with engine.begin() as connection:
        await connection.execute(
            __import__("sqlalchemy").text(
                "CREATE EXTENSION IF NOT EXISTS vector"
            )
        )

        await connection.run_sync(Base.metadata.create_all)

    print("Database tables created successfully.")


async def main():
    await create_tables()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())