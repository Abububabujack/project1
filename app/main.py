"""Точка входа FastAPI.

Запуск из корня проекта:
    uvicorn app.main:app --reload
"""

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from .api import books, categories
from .db.db import get_db

app = FastAPI(
    title="Books API",
    description=(
        "API для управления категориями и книгами. "
        "Данные хранятся в PostgreSQL; операции с БД выполняются через SQLAlchemy."
    ),
    version="1.0.0",
)

app.include_router(categories.router)
app.include_router(books.router)


@app.get("/health", tags=["Health"], summary="Проверить доступность API и БД")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API запущен, но база данных недоступна",
        ) from exc
    return {"status": "ok", "database": "connected"}
