from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from process_project import process_project

app = FastAPI()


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

        result = process_project(data.matrix, data.column)
        return {"status": "success", "result_matrix": result}
    except Exception:
        return {"status": "error", "result_matrix": []}
