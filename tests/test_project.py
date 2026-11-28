import project

from input_project import input_project
from output_project import output_project
from process_project import process_project
from server import delete_column_api, MatrixRequest


# Проверка ввода

def test_input_valid_data(monkeypatch):
    values = iter(["2", "2", "1", "2", "3", "4", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(values))

    matrix, column = input_project()

    assert matrix == [[1.0, 2.0], [3.0, 4.0]]
    assert column == 2


def test_input_invalid_data(monkeypatch, capsys):
    values = iter([
        "0", "2", "2", "2",
        "abc", "1", "2", "3", "4",
        "abc", "5", "2"
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(values))

    matrix, column = input_project()

    assert matrix == [[1.0, 2.0], [3.0, 4.0]]
    assert column == 2

    output = capsys.readouterr().out
    assert "больше нуля" in output
    assert "Введите число" in output
    assert "Такого столбца нет" in output
    assert "Введите целое число" in output


# Проверка вывода

def test_output_matrix(capsys):
    output_project([[1, 2], [3, 4]], "Исходная матрица:")

    captured = capsys.readouterr()

    assert captured.out == (
        "Исходная матрица:\n"
        "[1, 2]\n"
        "[3, 4]\n"
    )


# Проверка процесса

def test_delete_column():
    matrix = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
    result = process_project(matrix, 1)
    assert result == [[2.0, 3.0], [5.0, 6.0]]


def test_delete_middle_column():
    result = process_project([[1, 2, 3], [4, 5, 6]], 2)
    assert result == [[1, 3], [4, 6]]


def test_delete_first_column():
    result = process_project([[1, 2], [3, 4]], 1)
    assert result == [[2], [4]]


def test_invalid_column():
    result = process_project([[1, 2], [3, 4]], 5)
    assert result == [[1, 2], [3, 4]]


# Проверка сервера

def test_delete_column_api():
    data = MatrixRequest(matrix=[[1, 2, 3], [4, 5, 6]], column=2)

    result = delete_column_api(data)

    assert result["status"] == "success"
    assert result["result_matrix"] == [[1, 3], [4, 6]]


# Проверка клиентской части

def test_client_success(monkeypatch, capsys):
    monkeypatch.setattr(
        project,
        "input_project",
        lambda: ([[1, 2], [3, 4]], 2)
    )

    monkeypatch.setattr(
        project,
        "output_project",
        lambda matrix, text: print(text, matrix)
    )

    class FakeResponse:
        status_code = 200

        def json(self):
            return {
                "status": "success",
                "result_matrix": [[1], [3]]
            }

    def fake_post(url, json):
        assert url == "http://127.0.0.1:8000/api/delete_column"
        assert json == {
            "matrix": [[1, 2], [3, 4]],
            "column": 2
        }
        return FakeResponse()

    monkeypatch.setattr(project.requests, "post", fake_post)
    monkeypatch.setattr("builtins.input", lambda _: "")

    project.main()

    output = capsys.readouterr().out
    assert "Матрица после удаления:" in output


def test_client_server_error(monkeypatch, capsys):
    monkeypatch.setattr(
        project,
        "input_project",
        lambda: ([[1, 2]], 2)
    )
    monkeypatch.setattr(
        project,
        "output_project",
        lambda matrix, text: None
    )

    class FakeResponse:
        status_code = 200

        def json(self):
            return {"status": "error", "result_matrix": []}

    monkeypatch.setattr(
        project.requests,
        "post",
        lambda url, json: FakeResponse()
    )
    monkeypatch.setattr("builtins.input", lambda _: "")

    project.main()

    output = capsys.readouterr().out
    assert "Ошибка обработки на сервере." in output


def test_client_non_200_response(monkeypatch):
    monkeypatch.setattr(
        project,
        "input_project",
        lambda: ([[1, 2]], 2)
    )
    monkeypatch.setattr(
        project,
        "output_project",
        lambda matrix, text: None
    )

    class FakeResponse:
        status_code = 500

    monkeypatch.setattr(
        project.requests,
        "post",
        lambda url, json: FakeResponse()
    )
    monkeypatch.setattr("builtins.input", lambda _: "")

    project.main()
