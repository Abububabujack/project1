from decimal import Decimal

from .db import crud
from .db.db import Base, SessionLocal, engine
from .db.models import Book, Category  # noqa: F401 — регистрирует модели в metadata

INITIAL_DATA = {
    "Художественная литература": [
        {
            "title": "Мастер и Маргарита",
            "description": "Роман Михаила Булгакова.",
            "price": Decimal("650.00"),
        },
        {
            "title": "Преступление и наказание",
            "description": "Роман Фёдора Достоевского.",
            "price": Decimal("590.00"),
        },
        {
            "title": "Война и мир",
            "description": "Роман-эпопея Льва Толстого.",
            "price": Decimal("890.00"),
        },
    ],
    "Научно-популярная литература": [
        {
            "title": "Краткая история времени",
            "description": "Книга Стивена Хокинга о космологии.",
            "price": Decimal("720.00"),
        },
        {
            "title": "Sapiens. Краткая история человечества",
            "description": "Книга Юваля Ноя Харари об истории человечества.",
            "price": Decimal("950.00"),
        },
        {
            "title": "Эгоистичный ген",
            "description": "Книга Ричарда Докинза об эволюции.",
            "price": Decimal("810.00"),
        },
    ],
}


def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        for category_title, books_data in INITIAL_DATA.items():
            category = crud.get_category_by_title(session, category_title)
            if category is None:
                category = crud.create_category(session, category_title)
                print(f"Создана категория: {category.title}")
            else:
                print(f"Категория уже существует: {category.title}")

            for book_data in books_data:
                existing_book = crud.get_book_by_title(
                    session,
                    book_data["title"],
                    category_id=category.id,
                )
                if existing_book is None:
                    book = crud.create_book(
                        session=session,
                        title=book_data["title"],
                        description=book_data["description"],
                        price=book_data["price"],
                        category_id=category.id,
                        url=None,
                    )
                    print(f"  Добавлена книга: {book.title}")
                else:
                    print(f"  Книга уже существует: {existing_book.title}")

    print("\nИнициализация базы данных завершена.")


if __name__ == "__main__":
    initialize_database()
