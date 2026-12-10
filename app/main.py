from fastapi import FastAPI

from app.cache.redis import RedisCacheBackend
from app.routers.task import router

from contextlib import asynccontextmanager
from app.db.session import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    cache = RedisCacheBackend()
    app.state.task_cache = cache
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        yield
    finally:
        try:
            await cache.close()
        finally:
            await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(
    router,
    prefix="/api/v1"
)