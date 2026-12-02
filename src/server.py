
from getpass import getpass
from typing import List

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from database import create_db_engine
from process_project import process_project
from storage import save_operation

app = FastAPI()
app.state.db_engine = None


class MatrixRequest(BaseModel):
    matrix: List[List[float]]
    column: int


class MatrixResponse(BaseModel):
    status: str
    result_matrix: List[List[float]]


@app.post("/api/delete_column", response_model=MatrixResponse)
def delete_column_api(data: MatrixRequest):
    try:
        if not data.matrix or data.column < 1 or any(
            data.column > len(row) for row in data.matrix
        ):
            return {"status": "error", "result_matrix": []}

        if any(len(row) != len(data.matrix[0]) for row in data.matrix):
            return {"status": "error", "result_matrix": []}

        source = [row.copy() for row in data.matrix]

        result = process_project(data.matrix, data.column)

        if app.state.db_engine is not None:
            save_operation(
                app.state.db_engine,
                source,
                result,
                data.column,
            )

        return {"status": "success", "result_matrix": result}

    except Exception:
        return {"status": "error", "result_matrix": []}


if __name__ == "__main__":
    password = getpass("Password: ")
    engine = create_db_engine(password)
    app.state.db_engine = engine

    try:
        uvicorn.run(app, host="127.0.0.1", port=8000)
    finally:
        engine.dispose()
