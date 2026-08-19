# Text-to-SQL API

A FastAPI service that turns plain-English questions about a student database into SQL, executes that SQL against SQLite, and returns both the generated query and its results.

The included database contains a `STUDENT` table with the columns `NAME`, `COURSE`, `SECTION`, and `MARKS`.

## Architecture

```text
Client
  |
  | POST /api/v1/text-to-sql { "question": "..." }
  v
FastAPI (`api/main.py`)
  |
  v
Query service (`app/services/sqlRequestResponse.py`)
  |                         |
  |                         +--> SQLite (`app/db_output/student.db`)
  |                                executes generated SQL and fetches rows
  v
Prompt template (`app/services/prompt.py`)
  |
  v
LangChain + Groq LLM (`app/services/llm.py`)
  |
  v
SQL query string
```

## System design

| Component | Responsibility |
| --- | --- |
| API layer | Defines the HTTP endpoints and validates the request body with Pydantic. |
| Prompt layer | Supplies the database schema, examples, and output constraints to the model. |
| LLM layer | Calls Groq's `openai/gpt-oss-20b` model with deterministic temperature (`0`). |
| Query service | Builds the LangChain pipeline, obtains SQL, runs it, and formats the response. |
| Data layer | Stores student records in the local SQLite database. |

### Request lifecycle

1. A client sends an English question.
2. The prompt tells the model about the `STUDENT` schema and asks for SQL only.
3. Groq generates a SQL statement.
4. The service executes the statement on `app/db_output/student.db`.
5. The API returns the original question, generated SQL, and SQLite result rows.

## Requirements

- Python 3.11
- [Pipenv](https://pipenv.pypa.io/)
- A Groq API key

## Installation

1. Clone the repository and enter it.

   ```bash
   git clone <repository-url>
   cd text-to-sql
   ```

2. Install project packages.

   ```bash
   pipenv install
   ```

3. Set your Groq API key in your shell.

   ```bash
   export GROQ_API_KEY="your-groq-api-key"
   ```

   You can instead put `GROQ_API_KEY=your-groq-api-key` in a `.env` file. To load that file automatically, add `load_dotenv()` in `app/services/llm.py`; the package is already installed.

4. Create and seed the SQLite database.

   ```bash
   pipenv run python -m app.database.database
   ```

   This creates `app/db_output/student.db` and inserts five sample students. Run it once on a new database: running it again inserts the sample rows again.

## Run the API

Start the development server from the repository root:

```bash
pipenv run uvicorn api.main:app --reload
```

The service is available at `http://127.0.0.1:8000`.

FastAPI also provides interactive API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API

### Health endpoint

`GET /`

Response:

```json
{
  "message": "Text-to-SQL API is running"
}
```

### Convert text to SQL and execute it

`POST /api/v1/text-to-sql`

Request body:

```json
{
  "question": "Show all students in the Data Science course"
}
```

Example request:

```bash
curl -X POST 'http://127.0.0.1:8000/api/v1/text-to-sql' \
  -H 'Content-Type: application/json' \
  -d '{"question":"How many student records are present?"}'
```

Example response:

```json
{
  "question": "How many student records are present?",
  "sql": "SELECT COUNT(*) FROM STUDENT;",
  "result": [[5]]
}
```

`result` is a JSON array of rows. Each row is returned as an array because SQLite query results are tuples in Python.

## Project structure

```text
.
├── api/
│   └── main.py                    # FastAPI application and routes
├── app/
│   ├── database/
│   │   └── database.py            # Creates and seeds the STUDENT table
│   ├── db_output/
│   │   └── student.db             # Local SQLite database
│   └── services/
│       ├── llm.py                 # Groq/LangChain model configuration
│       ├── prompt.py              # Text-to-SQL prompt and schema context
│       └── sqlRequestResponse.py  # SQL generation and database execution
└── Pipfile                        # Python dependencies and Python version
```

## Dependencies

| Package | Purpose |
| --- | --- |
| FastAPI | HTTP API framework |
| Uvicorn | ASGI development server |
| LangChain / langchain-core | Prompt and LLM pipeline composition |
| langchain-groq | Groq chat-model integration |
| python-dotenv | Optional loading of environment variables from `.env` |

## Important notes

- The application executes model-generated SQL directly. Use only a restricted, read-only database account or add SQL validation before deploying this design to a production environment.
- The prompt is tailored specifically to the `STUDENT` schema. Update `app/services/prompt.py` when the database schema changes.
- The database path is relative to the repository root, so start Uvicorn from that directory.
