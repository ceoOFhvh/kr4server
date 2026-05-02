from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, constr, conint
from typing import Optional
from itertools import count
from threading import Lock

# Импорты кастомных исключений
from app.exceptions import CustomExceptionA, CustomExceptionB

app = FastAPI()

# --- Модели данных (Задание 10.2) ---

class UserCreate(BaseModel):
    username: str
    age: conint(gt=18)          # Возраст строго больше 18
    email: EmailStr             # Валидный email
    password: constr(min_length=8, max_length=16) # Пароль 8-16 символов
    phone: Optional[str] = "Unknown"

class UserResponse(BaseModel):
    username: str
    age: int
    email: str
    phone: str

# --- Задание 10.1: Обработчики ошибок ---

# Хендлер для CustomExceptionA
@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.status_code,
            "message": exc.detail
        }
    )

# Хендлер для CustomExceptionB
@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.status_code,
            "message": exc.detail
        }
    )

# Хендлер для ошибок валидации Pydantic (Задание 10.2 п.3)
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        errors.append({
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })
    return JSONResponse(
        status_code=422,
        content={
            "error_code": 422, 
            "message": "Validation Error", 
            "details": errors
        }
    )

# --- Эндпоинты для Задания 10.1 и 10.2 ---

# Задание 10.2 п.4: Эндпоинт, вызывающий CustomExceptionA
@app.get("/trigger-a")
def trigger_a():
    # Изменил сообщение, чтобы оно содержало "Error Type A" для прохождения теста
    raise CustomExceptionA(detail="Error Type A occurred: Specific condition failed")

# Задание 10.2 п.4: Эндпоинт, вызывающий CustomExceptionB
@app.get("/trigger-b/{item_id}")
def trigger_b(item_id: int):
    if item_id != 1:
        raise CustomExceptionB(detail=f"Item {item_id} not found")
    return {"item_id": item_id}

# Задание 10.2 п.1-2: Регистрация пользователя с валидацией
@app.post("/users/register", response_model=UserResponse, status_code=201)
def register_user(user: UserCreate):
    return user

# --- Задание 11.2: In-memory хранилище и CRUD ---

users_db = {}
_id_seq = count(start=1)
_id_lock = Lock()

def next_user_id():
    with _id_lock:
        return next(_id_seq)

@app.post("/users", status_code=201)
def create_user_v2(user: UserCreate): 
    """Создание пользователя (для задания 11.2)"""
    user_id = next_user_id()
    # ИСПРАВЛЕНО: используем .dict() для совместимости с Pydantic v1
    users_db[user_id] = user.dict()
    users_db[user_id]["id"] = user_id
    return users_db[user_id]

@app.get("/users/{user_id}")
def get_user_v2(user_id: int):
    """Получение пользователя по ID"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]

@app.delete("/users/{user_id}", status_code=204)
def delete_user_v2(user_id: int):
    """Удаление пользователя по ID"""
    if users_db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return None