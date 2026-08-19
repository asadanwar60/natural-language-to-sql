from app.services.llm import llm
import sqlite3
from app.services.prompt import groq_sys_prompt
from langchain_core.output_parsers import StrOutputParser

def get_sql_query(user_query):
    chain = groq_sys_prompt | llm | StrOutputParser()
    response = chain.invoke({"user_query": user_query})
    return response


def return_sql_response(sql_query):
    database = "app/db_output/student.db"
    with sqlite3.connect(database) as conn:
        return conn.execute(sql_query).fetchall()


def process_query(user_query):
    sql_query = get_sql_query(user_query)
    result = return_sql_response(sql_query)

    return {
        "question": user_query,
        "sql": sql_query,
        "result": result
    }