from getpass import getpass

from sqlalchemy import (
    create_engine,
    URL,
    Column,
    Integer,
    Double,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Matrix(Base):
    __tablename__ = "matrices"

    id = Column(Integer, primary_key=True)
    rows_count = Column(Integer, nullable=False)
    columns_count = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("rows_count > 0"),
        CheckConstraint("columns_count >= 0"),
    )


class MatrixElement(Base):
    __tablename__ = "matrix_elements"

    matrix_id = Column(
        Integer,
        ForeignKey("matrices.id"),
        primary_key=True,
    )
    row_index = Column(Integer, primary_key=True)
    column_index = Column(Integer, primary_key=True)
    value = Column(Double, nullable=False)


class Operation(Base):
    __tablename__ = "operations"

    id = Column(Integer, primary_key=True)
    source_matrix_id = Column(
        Integer,
        ForeignKey("matrices.id"),
        nullable=False,
    )
    result_matrix_id = Column(
        Integer,
        ForeignKey("matrices.id"),
        nullable=False,
    )
    deleted_column = Column(Integer, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


def create_db_engine(password, database="matrix_db"):
    url = URL.create(
        "postgresql+psycopg",
        username="postgres",
        password=password,
        host="localhost",
        port=5432,
        database=database,
    )
    return create_engine(url)


if __name__ == "__main__":
    password = getpass("Password: ")
    engine = create_db_engine(password)
    Base.metadata.create_all(engine)
    print("Таблицы успешно созданы.")
    engine.dispose()
