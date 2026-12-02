
# Документация базы данных

## 1. Общая информация

- Проект: система обработки матриц.
- Вариант: 13.
- СУБД: PostgreSQL.
- ORM: SQLAlchemy.
- Веб-фреймворк: Flask.
- Название базы данных: matrix_db.

## 2. Структура базы данных

### Таблица matrices

Хранит информацию о размерах матриц.

| Поле | Тип данных | Ключ |
|---|---|---|
| id | INTEGER | PK |
| rows_count | INTEGER | |
| columns_count | INTEGER | |

### Таблица matrix_elements

Хранит числовые значения элементов матриц.

| Поле | Тип данных | Ключ |
|---|---|---|
| matrix_id | INTEGER | PK, FK |
| row_index | INTEGER | PK |
| column_index | INTEGER | PK |
| value | DOUBLE PRECISION | |

### Таблица operations

Хранит историю выполненных операций.

| Поле | Тип данных | Ключ |
|---|---|---|
| id | INTEGER | PK |
| source_matrix_id | INTEGER | FK |
| result_matrix_id | INTEGER | FK |
| deleted_column | INTEGER | |
| created_at | TIMESTAMP WITH TIME ZONE | |

## 3. Связи между таблицами

- matrices — matrix_elements: один ко многим.
- matrices — operations: один ко многим
  (исходная матрица).
- matrices — operations: один ко многим
  (результат обработки).

Структура базы данных соответствует третьей
нормальной форме (3НФ).

## 4. REST API

Адрес сервера: http://127.0.0.1:5000

| Метод | Адрес | Назначение |
|---|---|---|
| GET | /api/operations | Получение истории |
| GET | /api/operations/1 | Получение операции |
| POST | /api/operations | Создание операции |
| PUT | /api/operations/1 | Изменение операции |
| DELETE | /api/operations/1 | Удаление операции |

## 5. Примеры запросов и ответов

### GET — получение операции

Запрос:

GET /api/operations/1

Пример ответа (200 OK):

```json
{
    "id": 1,
    "source_matrix": [[1, 2, 3], [4, 5, 6]],
    "result_matrix": [[1, 3], [4, 6]],
    "deleted_column": 2,
    "created_at": "2026-12-02T20:31:20+03:00"
}
```

### POST — создание операции

Запрос:

POST /api/operations

```json
{
    "matrix": [[1, 2, 3], [4, 5, 6]],
    "column": 2
}
```

Пример ответа (201 Created):

```json
{
    "id": 8,
    "status": "success",
    "result_matrix": [[1, 3], [4, 6]]
}
```

### PUT — изменение операции

Запрос:

PUT /api/operations/8

```json
{
    "matrix": [[1, 2, 3], [4, 5, 6]],
    "column": 1
}
```

Ответ (200 OK):

```json
{
    "status": "success"
}
```

### DELETE — удаление операции

Запрос:

DELETE /api/operations/8

Ответ (200 OK):

```json
{
    "status": "success"
}
```

## 6. Коды ответов

| Код | Описание |
|---|---|
| 200 | Запрос успешно выполнен |
| 201 | Операция создана |
| 400 | Некорректные входные данные |
| 404 | Операция не найдена |
