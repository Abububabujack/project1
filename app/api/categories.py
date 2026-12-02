from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import crud
from ..db.db import get_db
from ..schemas import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("/", response_model=list[CategoryRead], summary="Получить все категории")
def list_categories(db: Session = Depends(get_db)):
    return crud.get_categories(db)


@router.get(
    "/{category_id}",
    response_model=CategoryRead,
    summary="Получить категорию по ID",
)
def read_category(category_id: int, db: Session = Depends(get_db)):
    category = crud.get_category(db, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    return category


@router.post(
    "/",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать категорию",
)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    if crud.get_category_by_title(db, payload.title):
        raise HTTPException(status_code=409, detail="Категория с таким названием уже существует")
    try:
        return crud.create_category(db, payload.title)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Не удалось создать категорию: проверьте уникальность названия")


@router.patch(
    "/{category_id}",
    response_model=CategoryRead,
    summary="Изменить категорию",
)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
):
    category = crud.get_category(db, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    duplicate = crud.get_category_by_title(db, payload.title)
    if duplicate is not None and duplicate.id != category_id:
        raise HTTPException(status_code=409, detail="Категория с таким названием уже существует")

    try:
        return crud.update_category(db, category_id, payload.title)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Не удалось обновить категорию: проверьте уникальность названия")


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить категорию",
    description="При удалении категории также удаляются связанные с ней книги.",
)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    if not crud.delete_category(db, category_id):
        raise HTTPException(status_code=404, detail="Категория не найдена")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
