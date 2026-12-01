from .db import crud
from .db.db import SessionLocal
from .db.models import Book, Category  # noqa: F401 — регистрирует модели


def main() -> None:
    with SessionLocal() as session:
        categories = crud.get_categories(session)

        print("=" * 60)
        print("КАТЕГОРИИ")
        print("=" * 60)
        if not categories:
            print("Категорий пока нет. Сначала выполните: python -m app.init_db")
        else:
            for category in categories:
                print(f"{category.id}. {category.title}")

        print("\n" + "=" * 60)
        print("КНИГИ")
        print("=" * 60)
        books = crud.get_books(session)
        if not books:
            print("Книг пока нет. Сначала выполните: python -m app.init_db")
        else:
            for book in books:
                category_title = book.category.title if book.category else "Без категории"
                print(f"\nID: {book.id}")
                print(f"Название: {book.title}")
                print(f"Описание: {book.description or 'не указано'}")
                print(f"Цена: {book.price} руб.")
                print(f"URL: {book.url or 'не указан'}")
                print(f"Категория: {category_title}")


if __name__ == "__main__":
    main()

