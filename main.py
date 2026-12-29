import hashlib
import logging
import os
import secrets
from collections.abc import Generator
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from mysql.connector import IntegrityError, MySQLConnection
from pydantic import BaseModel, EmailStr, Field, field_validator

load_dotenv()

app = FastAPI(title="Users CRUD")
logger = logging.getLogger(__name__)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.exception_handler(mysql.connector.Error)
async def handle_mysql_error(
    _request: Request, error: mysql.connector.Error
) -> JSONResponse:
    logger.error(
        "MySQL request failed.",
        exc_info=(type(error), error, error.__traceback__),
    )
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": (
                "MySQL request failed. Check the connection settings in .env "
                "and confirm the database and users table exist."
            )
        },
    )


class UserFields(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: EmailStr

    @field_validator("firstname", "lastname")
    @classmethod
    def clean_name(cls, value: str) -> str:
        name = value.strip()
        if not name:
            raise ValueError("Name cannot be blank.")
        return name


class UserCreate(UserFields):
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(UserFields):
    password: str | None = Field(default=None, min_length=8, max_length=128)

    @field_validator("password", mode="before")
    @classmethod
    def blank_password_keeps_current(cls, value: str | None) -> str | None:
        return None if value == "" else value


class UserResponse(BaseModel):
    id: int
    firstname: str
    lastname: str
    emailid: EmailStr


def get_db_connection() -> Generator[MySQLConnection, None, None]:
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "crud-python"),
    )
    try:
        yield connection
    finally:
        connection.close()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 310_000
    )
    return f"{salt.hex()}${password_hash.hex()}"


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/users", response_model=list[UserResponse])
def list_users(connection: MySQLConnection = Depends(get_db_connection)) -> list[dict]:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, firstname, lastname, emailid FROM users ORDER BY id DESC"
        )
        return cursor.fetchall()
    finally:
        cursor.close()


@app.post(
    "/api/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    user: UserCreate, connection: MySQLConnection = Depends(get_db_connection)
) -> dict:
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (firstname, lastname, emailid, password)
            VALUES (%s, %s, %s, %s)
            """,
            (
                user.firstname,
                user.lastname,
                user.emailid,
                hash_password(user.password),
            ),
        )
        connection.commit()
        return {
            "id": cursor.lastrowid,
            "firstname": user.firstname,
            "lastname": user.lastname,
            "emailid": user.emailid,
        }
    except IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    finally:
        cursor.close()


@app.put("/api/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserUpdate,
    connection: MySQLConnection = Depends(get_db_connection),
) -> dict:
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (user_id,))
        if cursor.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
            )

        if user.password:
            cursor.execute(
                """
                UPDATE users
                SET firstname = %s, lastname = %s, emailid = %s, password = %s
                WHERE id = %s
                """,
                (
                    user.firstname,
                    user.lastname,
                    user.emailid,
                    hash_password(user.password),
                    user_id,
                ),
            )
        else:
            cursor.execute(
                """
                UPDATE users
                SET firstname = %s, lastname = %s, emailid = %s
                WHERE id = %s
                """,
                (user.firstname, user.lastname, user.emailid, user_id),
            )
        connection.commit()
        return {
            "id": user_id,
            "firstname": user.firstname,
            "lastname": user.lastname,
            "emailid": user.emailid,
        }
    except IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    finally:
        cursor.close()


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int, connection: MySQLConnection = Depends(get_db_connection)
) -> None:
    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
            )
        connection.commit()
    finally:
        cursor.close()
