from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import crud
from ..db.db import get_db
from ..schemas import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=list[BookRead], summary="Получить список книг")
def list_books(
    category_id: int | None = Query(default=None, gt=0, description="Фильтр по ID категории"),
    db: Session = Depends(get_db),
):
    if category_id is not None and crud.get_category(db, category_id) is None:
        raise HTTPException(status_code=404, detail="Категория для фильтра не найдена")
    return crud.get_books(db, category_id=category_id)


@router.get("/{book_id}", response_model=BookRead, summary="Получить книгу по ID")
def read_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return book


@router.post(
    "/",
    response_model=BookRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать книгу",
)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    if crud.get_category(db, payload.category_id) is None:
        raise HTTPException(status_code=404, detail="Указанная категория не найдена")
    try:
        return crud.create_book(
            session=db,
            title=payload.title,
            description=payload.description,
            price=payload.price,
            url=payload.url,
            category_id=payload.category_id,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Не удалось создать книгу: проверьте связанные данные")


@router.patch("/{book_id}", response_model=BookRead, summary="Изменить книгу")
def update_book(book_id: int, payload: BookUpdate, db: Session = Depends(get_db)):
    if crud.get_book(db, book_id) is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")

    changes = payload.model_dump(exclude_unset=True)
    if "category_id" in changes and crud.get_category(db, changes["category_id"]) is None:
        raise HTTPException(status_code=404, detail="Указанная категория не найдена")

    try:
        return crud.update_book(db, book_id, **changes)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Не удалось обновить книгу: проверьте связанные данные")


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить книгу",
)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    if not crud.delete_book(db, book_id):
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
