
import requests

import project
from process_project import process_project
from server import delete_column_api, MatrixRequest


def test_zero_column():
    matrix = [[1, 2], [3, 4]]
    result = process_project(matrix, 0)

    assert result == [[1, 2], [3, 4]]


def test_invalid_column_api():
    data = MatrixRequest(
        matrix=[[1, 2], [3, 4]],
        column=5
    )

    result = delete_column_api(data)

    assert result["status"] == "error"


def test_server_unavailable(monkeypatch):
    monkeypatch.setattr(
        project,
        "input_project",
        lambda: ([[1, 2]], 1)
    )

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError(
            "Сервер недоступен"
        )

    monkeypatch.setattr(
        project.requests, "post", fake_post
    )

    monkeypatch.setattr(
        "builtins.input", lambda _: ""
    )

    project.main()
