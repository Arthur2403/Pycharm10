from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Path, Query, status
from pydantic import BaseModel, EmailStr, Field

from .books import books_db

router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users (Читачі)"],
)

users_db: dict[int, dict] = {}
user_id_counter = 1


class UserCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    phone: str = Field(pattern=r"^\+380\d{9}$")


class UserRead(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    borrowed_books: list[int]


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserCreate) -> dict:
    global user_id_counter
    user_id = user_id_counter
    user_id_counter += 1
    user = {
        "id": user_id,
        **payload.model_dump(),
        "borrowed_books": [],
    }
    users_db[user_id] = user
    return user


@router.get("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
def get_current_user(
    x_user_id: Annotated[int, Header(alias="X-User-ID", ge=1)],
) -> dict:
    user = users_db.get(x_user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/{user_id}", response_model=UserRead, status_code=status.HTTP_200_OK)
def get_user(user_id: Annotated[int, Path(ge=1)]) -> dict:
    user = users_db.get(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post(
    "/{user_id}/borrow/{book_id}",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
)
def borrow_book(
    user_id: Annotated[int, Path(ge=1)],
    book_id: Annotated[int, Path(ge=1)],
    days: Annotated[int, Query(ge=1, le=90)] = 14,
) -> dict:
    user = users_db.get(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    book = books_db.get(book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    if book["available_copies"] <= 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No available copies of this book",
        )

    book["available_copies"] -= 1
    user["borrowed_books"].append(book_id)
    user["last_borrow_days"] = days
    return user