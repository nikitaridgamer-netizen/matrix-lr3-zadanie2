
from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import (
    create_db_engine,
    Matrix,
    MatrixElement,
    Operation,
)


def save_matrix(session, data):
    matrix = Matrix(
        rows_count=len(data),
        columns_count=len(data[0]),
    )

    session.add(matrix)
    session.flush()

    for i, row in enumerate(data, start=1):
        for j, value in enumerate(row, start=1):
            session.add(
                MatrixElement(
                    matrix_id=matrix.id,
                    row_index=i,
                    column_index=j,
                    value=value,
                )
            )

    return matrix.id


def save_operation(engine, source, result, column):
    with Session(engine) as session:
        with session.begin():
            source_id = save_matrix(session, source)
            result_id = save_matrix(session, result)

            operation = Operation(
                source_matrix_id=source_id,
                result_matrix_id=result_id,
                deleted_column=column,
            )

            session.add(operation)
            session.flush()

            return operation.id


def load_matrix(session, matrix_id):
    matrix = session.get(Matrix, matrix_id)

    result = [
        [0.0] * matrix.columns_count
        for _ in range(matrix.rows_count)
    ]

    query = select(MatrixElement).where(
        MatrixElement.matrix_id == matrix_id
    )

    for element in session.scalars(query):
        result[element.row_index - 1][
            element.column_index - 1
        ] = element.value

    return result


def show_history(engine):
    with Session(engine) as session:
        query = select(Operation).order_by(Operation.id)

        for operation in session.scalars(query):
            print("Операция:", operation.id)
            print("Дата:", operation.created_at)

            print(
                "Исходная матрица:",
                load_matrix(session, operation.source_matrix_id),
            )

            print("Удалённый столбец:", operation.deleted_column)

            print(
                "Результат:",
                load_matrix(session, operation.result_matrix_id),
            )

            print("-" * 40)


if __name__ == "__main__":
    engine = create_db_engine(getpass("Password: "))
    show_history(engine)
    engine.dispose()
