from fastapi import FastAPI
from pydantic import BaseModel

from app.services.sqlRequestResponse import process_query


app = FastAPI(title="Text-to-SQL API")


class SQLRequest(BaseModel):
    question: str


@app.get("/")
def root():
    return {"message": "Text-to-SQL API is running"}


@app.post("/api/v1/text-to-sql")
def text_to_sql(request: SQLRequest):
    return process_query(request.question)