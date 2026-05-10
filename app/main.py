import logging

from fastapi import FastAPI

from app.common.middlewares.error_handler import ErrorHandlerMiddleware
from app.common.middlewares.logging import RequestLoggingMiddleware
from app.features.items import router as items_router
from app.infrastructure.database.base import Base, engine

logging.basicConfig(level=logging.INFO)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI SQLite Template", version="1.0.0")

app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(RequestLoggingMiddleware)

app.include_router(items_router.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
