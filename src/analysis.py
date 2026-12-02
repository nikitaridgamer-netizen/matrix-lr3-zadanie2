
from getpass import getpass

import pandas as pd

from database import create_db_engine


def analyze_data(engine):
    query = """
        SELECT operations.deleted_column,
               matrices.rows_count,
               matrices.columns_count
        FROM operations
        JOIN matrices
        ON operations.source_matrix_id = matrices.id
    """

    data = pd.read_sql(query, engine)

    if data.empty:
        print("Нет данных для анализа.")
        return

    print("Количество операций:", len(data))

    print("Среднее количество строк:",
          round(data["rows_count"].mean(), 2))

    print("Среднее количество столбцов:",
          round(data["columns_count"].mean(), 2))

    counts = data["deleted_column"].value_counts()

    print("Наиболее часто удаляемый столбец:",
          counts.idxmax())

    print("\nКоличество удалений каждого столбца:")
    print(counts.to_string())


if __name__ == "__main__":
    password = getpass("Password: ")
    engine = create_db_engine(password)

    analyze_data(engine)

    engine.dispose()
