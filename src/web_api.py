
from getpass import getpass
from math import isfinite

from flask import Flask, jsonify, request, render_template
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import create_db_engine, Operation
from process_project import process_project
from storage import load_matrix, save_operation, save_matrix

app = Flask(__name__)
engine = None


# Получение информации об операции
def operation_data(session, operation):
    return {
        "id": operation.id,
        "source_matrix": load_matrix(
            session, operation.source_matrix_id
        ),
        "result_matrix": load_matrix(
            session, operation.result_matrix_id
        ),
        "deleted_column": operation.deleted_column,
        "created_at": operation.created_at.isoformat()
    }


# Проверка правильности входных данных
def valid_data(matrix, column):
    if not isinstance(matrix, list) or not matrix:
        return False

    for row in matrix:
        if not isinstance(row, list):
            return False

    width = len(matrix[0])

    if type(column) is not int:
        return False

    if column < 1 or column > width:
        return False

    for row in matrix:
        if len(row) != width:
            return False

        for value in row:
            if type(value) not in (int, float):
                return False

            if not isfinite(value):
                return False

    return True


# Получение всех операций
@app.get("/api/operations")
def get_operations():
    with Session(engine) as session:
        operations = session.scalars(
            select(Operation).order_by(Operation.id)
        )

        result = []

        for operation in operations:
            result.append(operation_data(session, operation))

        return jsonify(result)


# Получение операции по её номеру
@app.get("/api/operations/<int:operation_id>")
def get_operation(operation_id):
    with Session(engine) as session:
        operation = session.get(Operation, operation_id)

        if operation is None:
            return jsonify({"error": "Операция не найдена"}), 404

        return jsonify(operation_data(session, operation))


# Создание новой операции
@app.post("/api/operations")
def create_operation():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Некорректные данные"}), 400

    matrix = data.get("matrix")
    column = data.get("column")

    if not valid_data(matrix, column):
        return jsonify({"error": "Некорректные данные"}), 400

    source = []

    for row in matrix:
        source.append(row.copy())

    result = process_project(matrix, column)

    operation_id = save_operation(
        engine, source, result, column
    )

    return jsonify({
        "id": operation_id,
        "status": "success",
        "result_matrix": result
    }), 201


# Изменение существующей операции
@app.put("/api/operations/<int:operation_id>")
def update_operation(operation_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Некорректные данные"}), 400

    matrix = data.get("matrix")
    column = data.get("column")

    if not valid_data(matrix, column):
        return jsonify({"error": "Некорректные данные"}), 400

    with Session(engine) as session:
        operation = session.get(Operation, operation_id)

        if operation is None:
            return jsonify({"error": "Операция не найдена"}), 404

        source_id = save_matrix(session, matrix)
        result = process_project(matrix, column)
        result_id = save_matrix(session, result)

        operation.source_matrix_id = source_id
        operation.result_matrix_id = result_id
        operation.deleted_column = column

        session.commit()

        return jsonify({"status": "success"})


# Удаление операции
@app.delete("/api/operations/<int:operation_id>")
def delete_operation(operation_id):
    with Session(engine) as session:
        operation = session.get(Operation, operation_id)

        if operation is None:
            return jsonify({"error": "Операция не найдена"}), 404

        session.delete(operation)
        session.commit()

        return jsonify({"status": "success"})


@app.get("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    password = getpass("Password: ")
    engine = create_db_engine(password)

    try:
        app.run(host="127.0.0.1", port=5000)
    finally:
        engine.dispose()
