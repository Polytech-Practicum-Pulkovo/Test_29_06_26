from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncpg
import bcrypt
import os

DATABASE_URL = os.getenv("DATABASE_URL")
SEED_DB = os.getenv("SEED_DB", "false").lower() == "true"


async def seed_database(pool: asyncpg.Pool) -> None:
    async with pool.acquire() as conn:
        count = await conn.fetchval("SELECT COUNT(*) FROM users")
        if count > 0:
            return

        test_users = [
            ("admin",    "admin123", "Иван Иванов",    "ivan.ivanov@company.ru",    "+7 (999) 000-00-01", "Администрация", "Директор"),
            ("petrov",   "pass123",  "Пётр Петров",    "p.petrov@company.ru",       "+7 (999) 111-11-11", "Разработка",    "Senior Developer"),
            ("sidorova", "qwerty",   "Анна Сидорова",  "a.sidorova@company.ru",     "+7 (999) 222-22-22", "Маркетинг",     "Маркетолог"),
        ]
        for login, password, full_name, email, phone, department, position in test_users:
            hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            await conn.execute(
                """INSERT INTO users (login, password_hash, full_name, email, phone, department, position)
                   VALUES ($1, $2, $3, $4, $5, $6, $7)""",
                login, hashed, full_name, email, phone, department, position,
            )
        print("Database seeded with test users.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = await asyncpg.create_pool(DATABASE_URL)
    if SEED_DB:
        await seed_database(app.state.pool)
    yield
    await app.state.pool.close()


app = FastAPI(title="Auth Service", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AuthRequest(BaseModel):
    login: str
    password: str


class AuthResponse(BaseModel):
    authenticated: bool


@app.post("/auth", response_model=AuthResponse)
async def authenticate(request: AuthRequest) -> AuthResponse:
    async with app.state.pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT password_hash FROM users WHERE login = $1",
            request.login,
        )
    if row is None:
        return AuthResponse(authenticated=False)

    is_valid = bcrypt.checkpw(
        request.password.encode("utf-8"),
        row["password_hash"].encode("utf-8"),
    )
    return AuthResponse(authenticated=is_valid)


@app.get("/health")
async def health():
    return {"status": "ok"}
