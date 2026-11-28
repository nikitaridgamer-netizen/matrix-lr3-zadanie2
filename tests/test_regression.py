import pytest
import requests

import project
from process_project import process_project
from server import MatrixRequest, delete_column_api


# Регрессионная проверка BUG-001

@pytest.mark.parametrize("column", [0, -1, 5])
def test_regression_invalid_column(column):
    matrix = [[1, 2], [3, 4]]

    result = process_project(matrix, column)

    assert result == [[1, 2], [3, 4]]


# Регрессионная проверка BUG-002

@pytest.mark.parametrize("column", [0, -1, 5])
def test_regression_invalid_api_request(column):
    data = MatrixRequest(
        matrix=[[1, 2], [3, 4]],
        column=column
    )

    result = delete_column_api(data)

    assert result["status"] == "error"


# Регрессионная проверка BUG-003

def test_regression_connection_error(monkeypatch, capsys):
    monkeypatch.setattr(
        project,
        "input_project",
        lambda: ([[1, 2]], 1)
    )

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        project.requests, "post", fake_post
    )
    monkeypatch.setattr("builtins.input", lambda _: "")

    project.main()

    output = capsys.readouterr().out
    assert "сервер недоступен" in output.lower()


# Проверка сохранения основной функциональности

@pytest.mark.parametrize("column, expected", [
    (1, [[2, 3], [5, 6]]),
    (2, [[1, 3], [4, 6]]),
    (3, [[1, 2], [4, 5]])
])
def test_regression_valid_column(column, expected):
    matrix = [[1, 2, 3], [4, 5, 6]]

    result = process_project(matrix, column)

    assert result == expected


def test_regression_valid_api_request():
    data = MatrixRequest(
        matrix=[[1, 2], [3, 4]],
        column=2
    )

    result = delete_column_api(data)

    assert result["status"] == "success"
    assert result["result_matrix"] == [[1], [3]]
