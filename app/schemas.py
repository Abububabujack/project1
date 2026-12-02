from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ORMBaseSchema(BaseModel):
    # Pydantic v2: разрешает создавать схему из объекта SQLAlchemy.
    model_config = ConfigDict(from_attributes=True)


# ------------------------------ CATEGORIES ------------------------------

class CategoryBase(BaseModel):
    title: str = Field(min_length=1, max_length=150, examples=["Фантастика"])

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Название категории не может быть пустым")
        return value


class CategoryCreate(CategoryBase):
    """Данные, необходимые для создания категории."""


class CategoryUpdate(CategoryBase):
    """Данные для изменения названия категории."""


class CategoryRead(ORMBaseSchema):
    """Категория в ответе API."""
    id: int
    title: str


# -------------------------------- BOOKS ---------------------------------

class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=255, examples=["Дюна"])
    description: str | None = Field(default=None, examples=["Фантастический роман."])
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2, examples=["750.00"])
    url: str | None = Field(default=None, max_length=500, examples=["https://example.com/book"])
    category_id: int = Field(gt=0, examples=[1])

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Название книги не может быть пустым")
        return value


class BookCreate(BookBase):
    """Данные, необходимые для создания книги."""


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    url: str | None = Field(default=None, max_length=500)
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Название книги не может быть пустым")
        return value

    @model_validator(mode="after")
    def validate_update_payload(self):
        if not self.model_fields_set:
            raise ValueError("Передайте хотя бы одно поле для обновления")
        for field in ("title", "price", "category_id"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"Поле {field} не может быть null")
        return self


class BookRead(ORMBaseSchema):
    id: int
    title: str
    description: str | None
    price: Decimal
    url: str | None
    category_id: int
