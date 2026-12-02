
import os

import pytest
from sqlalchemy.orm import Session
from analysis import analyze_data

import web_api
from database import Base, Operation, create_db_engine
from storage import save_operation, load_matrix, show_history


# Подключение к тестовой базе данных
@pytest.fixture
def engine():
    password = os.getenv("MATRIX_TEST_PASSWORD")

    if password is None:
        pytest.skip("Не указан пароль тестовой базы данных")

    engine = create_db_engine(password, "matrix_test_db")
    Base.metadata.create_all(engine)

    yield engine

    Base.metadata.drop_all(engine)
    engine.dispose()


# Подключение к REST API
@pytest.fixture
def client(engine, monkeypatch):
    monkeypatch.setattr(web_api, "engine", engine)
    return web_api.app.test_client()


# Проверка записи данных
def test_save_operation(engine):
    operation_id = save_operation(
        engine, [[1, 2, 3]], [[1, 3]], 2
    )

    with Session(engine) as session:
        operation = session.get(Operation, operation_id)
        assert operation is not None
        assert operation.deleted_column == 2


# Проверка чтения данных
def test_load_matrix(engine):
    operation_id = save_operation(
        engine, [[1, 2, 3]], [[1, 3]], 2
    )

    with Session(engine) as session:
        operation = session.get(Operation, operation_id)

        matrix = load_matrix(
            session, operation.source_matrix_id
        )

        assert matrix == [[1, 2, 3]]


# Проверка GET
def test_get_operations(client):
    client.post("/api/operations", json={
        "matrix": [[1, 2, 3]],
        "column": 2
    })

    response = client.get("/api/operations")

    assert response.status_code == 200
    assert len(response.json) == 1


# Проверка POST
def test_create_operation(client):
    response = client.post("/api/operations", json={
        "matrix": [[1, 2, 3]],
        "column": 2
    })

    assert response.status_code == 201
    assert response.json["result_matrix"] == [[1, 3]]


# Проверка PUT
def test_update_operation(client):
    response = client.post("/api/operations", json={
        "matrix": [[1, 2, 3]],
        "column": 2
    })

    operation_id = response.json["id"]
    url = f"/api/operations/{operation_id}"

    response = client.put(url, json={
        "matrix": [[1, 2, 3]],
        "column": 1
    })

    assert response.status_code == 200

    response = client.get(url)

    assert response.json["result_matrix"] == [[2, 3]]


# Проверка DELETE
def test_delete_operation(client):
    response = client.post("/api/operations", json={
        "matrix": [[1, 2, 3]],
        "column": 2
    })

    operation_id = response.json["id"]
    url = f"/api/operations/{operation_id}"

    response = client.delete(url)

    assert response.status_code == 200
    assert client.get(url).status_code == 404


# Проверка некорректных данных
def test_invalid_data(client):
    response = client.post("/api/operations", json={
        "matrix": [[1, 2, 3]],
        "column": 5
    })

    assert response.status_code == 400


# Проверка несуществующей операции
def test_missing_operation(client):
    response = client.get("/api/operations/99999")

    assert response.status_code == 404


# Проверка анализа пустой базы данных
def test_analysis_empty(engine, capsys):
    analyze_data(engine)

    output = capsys.readouterr().out

    assert "Нет данных для анализа" in output


# Проверка статистического анализа
def test_analysis(engine, capsys):
    save_operation(engine, [[1, 2, 3]], [[1, 3]], 2)

    analyze_data(engine)

    output = capsys.readouterr().out

    assert "Количество операций: 1" in output
    assert "Среднее количество строк: 1.0" in output
    assert "Среднее количество столбцов: 3.0" in output
    assert "Наиболее часто удаляемый столбец: 2" in output


# Проверка вывода истории операций
def test_show_history(engine, capsys):
    save_operation(engine, [[1, 2, 3]], [[1, 3]], 2)

    show_history(engine)

    output = capsys.readouterr().out

    assert "Удалённый столбец: 2" in output
    assert "Результат: [[1.0, 3.0]]" in output

