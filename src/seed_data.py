
from getpass import getpass

from sqlalchemy.orm import Session

from database import (
    create_db_engine,
    Matrix,
    MatrixElement,
    Operation,
)


def seed_data():
    password = getpass("Password: ")
    engine = create_db_engine(password)

    source = [[1, 2, 3], [4, 5, 6]]
    result = [[1, 3], [4, 6]]

    with Session(engine) as session:
        with session.begin():
            source_matrix = Matrix(
                rows_count=2,
                columns_count=3,
            )

            result_matrix = Matrix(
                rows_count=2,
                columns_count=2,
            )

            session.add_all([source_matrix, result_matrix])
            session.flush()

            for matrix, data in [
                (source_matrix, source),
                (result_matrix, result),
            ]:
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

            operation = Operation(
                source_matrix_id=source_matrix.id,
                result_matrix_id=result_matrix.id,
                deleted_column=2,
            )

            session.add(operation)

    engine.dispose()
    print("Тестовые данные успешно добавлены.")


if __name__ == "__main__":
    seed_data()
