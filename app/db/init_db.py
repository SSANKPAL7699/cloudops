import asyncio

import app.models

from app.db.base import Base
from app.db.session import engine


async def init_db():
    try:
        async with engine.begin() as connection:
            await connection.run_sync(
                Base.metadata.create_all
            )

        print("Database initialized successfully")
        print("Tables created:")

        for table in Base.metadata.tables:
            print(f" - {table}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_db())
