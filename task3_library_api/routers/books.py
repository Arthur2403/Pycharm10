from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/api/v1/books",
    tags=["Books (Книги)"],
)

books_db: dict[int, dict] = {}
book_id_counter = 1


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    isbn: str = Field(pattern=r"^\d{3}-\d-\d{4}-\d{4}-\d$")
    year: int = Field(ge=1800, le=2030)
    available_copies: int = Field(ge=0)


class BookRead(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    year: int
    available_copies: int


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=100)
    isbn: str | None = Field(default=None, pattern=r"^\d{3}-\d-\d{4}-\d{4}-\d$")
    year: int | None = Field(default=None, ge=1800, le=2030)
    available_copies: int | None = Field(default=None, ge=0)


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(payload: BookCreate) -> dict:
    global book_id_counter
    book_id = book_id_counter
    book_id_counter += 1
    book = {"id": book_id, **payload.model_dump()}
    books_db[book_id] = book
    return book


@router.get("", response_model=list[BookRead], status_code=status.HTTP_200_OK)
def list_books(
    author: Annotated[str | None, Query()] = None,
    year_from: Annotated[int | None, Query()] = None,
    year_to: Annotated[int | None, Query()] = None,
    available_only: Annotated[bool, Query()] = False,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[dict]:
    items = list(books_db.values())
    if author is not None:
        items = [b for b in items if author.lower() in b["author"].lower()]
    if year_from is not None:
        items = [b for b in items if b["year"] >= year_from]
    if year_to is not None:
        items = [b for b in items if b["year"] <= year_to]
    if available_only:
        items = [b for b in items if b["available_copies"] > 0]
    return items[skip : skip + limit]


@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
def get_book(book_id: Annotated[int, Path(ge=1)]) -> dict:
    book = books_db.get(book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@router.patch("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
def update_book(book_id: Annotated[int, Path(ge=1)], payload: BookUpdate) -> dict:
    book = books_db.get(book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    updates = payload.model_dump(exclude_unset=True)
    book.update(updates)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: Annotated[int, Path(ge=1)]) -> None:
    if book_id not in books_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    del books_db[book_id]