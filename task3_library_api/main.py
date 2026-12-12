from fastapi import FastAPI

from routers import books_router, users_router

app = FastAPI(title="Library API")

app.include_router(books_router)
app.include_router(users_router)