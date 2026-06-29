from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import asyncpg
import os

DATABASE_URL = os.getenv("DATABASE_URL")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = await asyncpg.create_pool(DATABASE_URL)
    yield
    await app.state.pool.close()


app = FastAPI(title="User Service", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/user/{login}")
async def get_user(login: str) -> dict:
    async with app.state.pool.acquire() as conn:
        row = await conn.fetchrow(
            """SELECT id, login, full_name, email, phone, department, position, created_at
               FROM users WHERE login = $1""",
            login,
        )
    if row is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return {
        "id":         row["id"],
        "login":      row["login"],
        "full_name":  row["full_name"],
        "email":      row["email"],
        "phone":      row["phone"],
        "department": row["department"],
        "position":   row["position"],
        "created_at": row["created_at"].isoformat() if row["created_at"] else None,
    }


@app.get("/health")
async def health():
    return {"status": "ok"}
