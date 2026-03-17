from fastapi import FastAPI, HTTPException
# FastAPI — главный класс фреймворка, создаём из него приложение
# HTTPException — кастомная ошибка, как твои TokenizerError/RpnError

from pydantic import BaseModel
# BaseModel — базовый класс для схем данных, наследуемся от него

from typing import Optional
# Optional — говорит что поле может быть None (необязательное)

app = FastAPI(title="Task Manager")
# app — экземпляр приложения, как Manage() у тебя
# title — название, отображается в Swagger (автодока по адресу /docs)

# Временное хранилище — потом заменим на PostgreSQL
# dict (словарь) id → задача
tasks: dict = {}
counter: int = 1  # счётчик id, пока без БД делаем вручную


# Схема задачи — что принимаем от пользователя
class TaskIn(BaseModel):
    # In — соглашение: схема для входящих данных (input — ввод)
    title: str                        # название, обязательное
    description: Optional[str] = None # описание, необязательное
    done: bool = False                # выполнено, по умолчанию False


# Схема ответа — что отдаём пользователю
class TaskOut(BaseModel):
    # Out — схема для исходящих данных (output — вывод)
    id: int                           # id добавляем только в ответе
    title: str
    description: Optional[str] = None
    done: bool


# --- Эндпоинты ---

@app.get("/tasks", response_model=list[TaskOut])
# response_model — говорит FastAPI какую схему использовать для ответа
# list[TaskOut] — список объектов TaskOut
def get_tasks():
    return list(tasks.values())  # values() — все значения словаря


@app.get("/tasks/{task_id}", response_model=TaskOut)
# {task_id} — path parameter (параметр пути), подставляется из URL
# например /tasks/3 → task_id = 3
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
        # status_code — HTTP статус (404 = не найдено)
        # detail — сообщение об ошибке в ответе
    return tasks[task_id]


@app.post("/tasks", response_model=TaskOut, status_code=201)
# status_code=201 — Created (создано), стандарт для POST
def create_task(task: TaskIn):
    # task: TaskIn — FastAPI автоматически берёт body запроса
    # и валидирует через Pydantic
    global counter  # говорим что используем внешний counter
    new_task = {"id": counter, **task.model_dump()}
    # model_dump() — превращает объект Pydantic в словарь
    # ** — распаковка словаря (как *args но для dict)
    tasks[counter] = new_task
    counter += 1
    return new_task


@app.put("/tasks/{task_id}", response_model=TaskOut)
# PUT — обновить задачу целиком
def update_task(task_id: int, task: TaskIn):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = {"id": task_id, **task.model_dump()}
    tasks[task_id] = updated
    return updated


@app.delete("/tasks/{task_id}", status_code=204)
# 204 No Content — успех, но тело ответа пустое (стандарт для DELETE)
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]


#uvicorn main:app --reload
# --reload — перезапускает сервер при изменении кода (только для разработки)