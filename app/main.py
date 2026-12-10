from fastapi import FastAPI

from app.routers.task import router

from contextlib import asynccontextmanager
from app.db.session import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()
    
app = FastAPI(lifespan=lifespan)

app.include_router(
    router,
    prefix="/api/v1"
)