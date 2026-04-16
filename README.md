# REST API для базы перевалов ФСТР

Проект реализует REST API на `FastAPI` для отправки, просмотра и редактирования данных о перевалах.

## Функциональность

- `POST /submitData` — создать новую запись о перевале
- `GET /submitData/{id}` — получить одну запись по идентификатору
- `PATCH /submitData/{id}` — обновить запись, если её статус равен `new`
- `GET /submitData/?user__email=<email>` — получить все записи пользователя по email

## Требования

- Python 3.10+
- PostgreSQL
- переменные окружения:
  - `FSTR_DB_HOST`
  - `FSTR_DB_PORT`
  - `FSTR_DB_LOGIN`
  - `FSTR_DB_PASS`

## Установка

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Создай таблицы в PostgreSQL из файла [sql](/home/eijoku/Study/SF/vsp/sql).

## Запуск

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Swagger будет доступен по адресу:

```text
http://127.0.0.1:8000/docs
```

## Примеры запросов

### Создание перевала

```http
POST /submitData
Content-Type: application/json
```

```json
{
  "beauty_title": "пер.",
  "title": "Пхия",
  "other_titles": "",
  "connect": "",
  "add_time": "2024-04-16 10:00:00",
  "user": {
    "email": "tourist@example.com",
    "fam": "Иванов",
    "name": "Иван",
    "otc": "Иванович",
    "phone": "+79990000000"
  },
  "coords": {
    "latitude": "45.3842",
    "longitude": "7.1525",
    "height": 1200
  },
  "level": {
    "winter": "",
    "summer": "1А",
    "autumn": "1А",
    "spring": ""
  },
  "images": [
    {
      "data": "https://example.com/photo.jpg",
      "title": "Седловина"
    }
  ]
}
```

### Получение перевала по id

```http
GET /submitData/1
```

### Обновление перевала

Редактирование возможно только если у записи статус `new`.
Поля пользователя `email`, `fam`, `name`, `otc`, `phone` изменять нельзя.

```http
PATCH /submitData/1
Content-Type: application/json
```

Тело запроса совпадает с `POST /submitData`.

Успешный ответ:

```json
{
  "state": 1,
  "message": null
}
```

Ответ при ошибке:

```json
{
  "state": 0,
  "message": "Редактирование возможно только для записей со статусом new."
}
```

### Получение всех записей пользователя

```http
GET /submitData/?user__email=tourist@example.com
```

## Тесты

Базовые API-тесты:

```bash
python -m unittest test_api.py
```

## Деплой

Для облачного запуска достаточно передать переменные окружения БД и стартовать приложение командой:

```bash
uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
```

Это подходит для контейнера, VM или простого PaaS, где порт передаётся через переменную `PORT`.
