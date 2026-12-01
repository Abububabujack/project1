from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Book, Category



def create_category(session: Session, title: str) -> Category:
    category = Category(title=title.strip())
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


def get_category(session: Session, category_id: int) -> Category | None:
    return session.get(Category, category_id)


def get_category_by_title(session: Session, title: str) -> Category | None:
    statement = select(Category).where(Category.title == title.strip())
    return session.scalar(statement)


def get_categories(session: Session) -> list[Category]:
    statement = select(Category).order_by(Category.id)
    return list(session.scalars(statement).all())


def update_category(
    session: Session, category_id: int, title: str | None = None
) -> Category | None:
    category = get_category(session, category_id)
    if category is None:
        return None

    if title is not None:
        category.title = title.strip()

    session.commit()
    session.refresh(category)
    return category


def delete_category(session: Session, category_id: int) -> bool:
    category = get_category(session, category_id)
    if category is None:
        return False

    session.delete(category)
    session.commit()
    return True



def create_book(
    session: Session,
    title: str,
    description: str | None,
    price: Decimal | int | float | str,
    category_id: int,
    url: str | None = None,
) -> Book:
    book = Book(
        title=title.strip(),
        description=description,
        price=Decimal(str(price)),
        url=url,
        category_id=category_id,
    )
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


def get_book(session: Session, book_id: int) -> Book | None:
    return session.get(Book, book_id)


def get_book_by_title(
    session: Session, title: str, category_id: int | None = None
) -> Book | None:
    statement = select(Book).where(Book.title == title.strip())
    if category_id is not None:
        statement = statement.where(Book.category_id == category_id)
    return session.scalar(statement)


def get_books(session: Session) -> list[Book]:
    statement = select(Book).order_by(Book.id)
    return list(session.scalars(statement).all())


def get_books_by_category(session: Session, category_id: int) -> list[Book]:
    statement = (
        select(Book)
        .where(Book.category_id == category_id)
        .order_by(Book.id)
    )
    return list(session.scalars(statement).all())


def update_book(
    session: Session,
    book_id: int,
    *,
    title: str | None = None,
    description: str | None = None,
    price: Decimal | int | float | str | None = None,
    url: str | None = None,
    category_id: int | None = None,
) -> Book | None:
    book = get_book(session, book_id)
    if book is None:
        return None

    if title is not None:
        book.title = title.strip()
    if description is not None:
        book.description = description
    if price is not None:
        book.price = Decimal(str(price))
    if url is not None:
        book.url = url
    if category_id is not None:
        book.category_id = category_id

    session.commit()
    session.refresh(book)
    return book


def delete_book(session: Session, book_id: int) -> bool:
    book = get_book(session, book_id)
    if book is None:
        return False

    session.delete(book)
    session.commit()
    return True
