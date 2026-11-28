from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import get_connection
from backend.sql_generator import generate_sql
from backend.sql_executor import execute_sql
from backend.query_history import (
    save_query_history,
    get_query_history
)

from backend.table_manager import (
    create_user_table,
    drop_user_table,
    rename_user_table
)


# =====================================================
# 1. FastAPI Application
# =====================================================

app = FastAPI(
    title="AI SQL Query Generator",
    description="An API for generating and executing SQL queries",
    version="1.0.0"
)


# =====================================================
# 2. CORS Configuration
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# 3. Request Models
# =====================================================

class ColumnDefinition(BaseModel):
    name: str
    data_type: str


class TableCreateRequest(BaseModel):
    table_name: str
    columns: list[ColumnDefinition]
    rows: list[dict[str, Any]] = Field(
        default_factory=list
    )


class QuestionRequest(BaseModel):
    question: str


class RenameTableRequest(BaseModel):
    new_name: str


# =====================================================
# 4. Home Endpoint
# =====================================================

@app.get("/")
def home():
    return {
        "message": "AI SQL Query Generator API is running"
    }



# =====================================================
# 5. Health Check
# =====================================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# =====================================================
# 6. Get All Students
# =====================================================

@app.get("/students")
def get_students():

    connection = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                student_id,
                name,
                email,
                department_id
            FROM students
        """)

        rows = cursor.fetchall()

        students = []

        for row in rows:

            students.append({
                "student_id": row[0],
                "name": row[1],
                "email": row[2],
                "department_id": row[3]
            })

        return {
            "students": students
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:

        if connection:
            connection.close()


# =====================================================
# 7. Get Students With Department Names
# =====================================================

@app.get("/students-with-departments")
def get_students_with_departments():

    connection = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                students.student_id,
                students.name,
                students.email,
                departments.department_name
            FROM students
            INNER JOIN departments
                ON students.department_id =
                   departments.department_id
        """)

        rows = cursor.fetchall()

        students = []

        for row in rows:

            students.append({
                "student_id": row[0],
                "name": row[1],
                "email": row[2],
                "department_name": row[3]
            })

        return {
            "students": students
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:

        if connection:
            connection.close()


# =====================================================
# 8. Create New User Table
# POST /tables
# =====================================================

@app.post("/tables")
def create_table(request: TableCreateRequest):

    try:

        result = create_user_table(
            table_name=request.table_name,

            columns=[
                column.model_dump()
                for column in request.columns
            ],

            rows=request.rows
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =====================================================
# 9. Get All Tables
# GET /tables
# =====================================================

@app.get("/tables")
def get_all_tables():

    connection = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        table_names = [
            row[0]
            for row in cursor.fetchall()
        ]

        tables = []

        for table_name in table_names:

            # Safely quote table name
            safe_table_name = table_name.replace(
                '"',
                '""'
            )

            # Get column information
            cursor.execute(
                f'PRAGMA table_info("{safe_table_name}")'
            )

            column_info = cursor.fetchall()

            columns = [
                {
                    "name": column[1],
                    "data_type": column[2]
                }

                for column in column_info
            ]

            # Get table rows
            cursor.execute(
                f'SELECT * FROM "{safe_table_name}" LIMIT 100'
            )

            rows = cursor.fetchall()

            column_names = [
                column[1]
                for column in column_info
            ]

            formatted_rows = [
                dict(zip(column_names, row))
                for row in rows
            ]

            tables.append({
                "table_name": table_name,
                "columns": columns,
                "rows": formatted_rows
            })

        return {
            "success": True,
            "tables": tables
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:

        if connection:
            connection.close()


# =====================================================
# 10. Rename Table
# PATCH /tables/{table_name}
# =====================================================

@app.patch("/tables/{table_name}")
def rename_table(
    table_name: str,
    request: RenameTableRequest
):

    try:

        result = rename_user_table(
            old_name=table_name,
            new_name=request.new_name
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =====================================================
# 11. Drop Table
# DELETE /tables/{table_name}
# =====================================================

@app.delete("/tables/{table_name}")
def delete_table(table_name: str):

    try:

        result = drop_user_table(table_name)

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =====================================================
# 12. AI SQL Query Endpoint
# POST /ask
# =====================================================

@app.post("/ask")
def ask_question(request: QuestionRequest):

    try:

        # Step 1: Generate SQL
        generated_sql = generate_sql(
            request.question
        )

        # Step 2: Validate and execute SQL
        execution_result = execute_sql(
            generated_sql
        )

        # Step 3: Save query history
        save_query_history(
            user_question=request.question,
            generated_sql=generated_sql,
            success=execution_result["success"],
            message=execution_result["message"]
        )

        # Step 4: Return response
        return {
            "question": request.question,
            "generated_sql": generated_sql,
            "success": execution_result["success"],
            "message": execution_result["message"],
            "data": execution_result["data"]
        }

    except Exception as error:

        error_message = str(error)

        # Save failed query
        save_query_history(
            user_question=request.question,
            generated_sql="",
            success=False,
            message=error_message
        )

        return {
            "question": request.question,
            "generated_sql": "",
            "success": False,
            "message": error_message,
            "data": []
        }


# =====================================================
# 13. Query History
# GET /history
# =====================================================

@app.get("/history")
def history():

    return {
        "history": get_query_history()
    }