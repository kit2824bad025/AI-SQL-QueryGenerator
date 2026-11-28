from backend.database import get_connection
from backend.sql_validator import validate_sql


def execute_sql(sql_query):
    """
    Validates and executes a read-only SQL query.
    """

    # Step 1: Validate SQL before execution
    validation_result = validate_sql(sql_query)

    if not validation_result["valid"]:
        return {
            "success": False,
            "message": validation_result["message"],
            "data": []
        }

    cleaned_sql = validation_result["sql"]

    connection = None

    try:

        # Step 2: Create database connection
        connection = get_connection()

        # Step 3: Enable SQLite read-only query mode
        connection.execute("PRAGMA query_only = ON")

        cursor = connection.cursor()

        # Step 4: Execute validated SQL
        cursor.execute(cleaned_sql)

        # Step 5: Check whether the query returns columns
        if cursor.description is None:
            return {
                "success": False,
                "message": "Only queries that return results are allowed.",
                "data": []
            }

        # Step 6: Get column names
        columns = [
            description[0]
            for description in cursor.description
        ]

        # Step 7: Fetch query results
        rows = cursor.fetchall()

        # Step 8: Convert rows into dictionaries
        data = [
            dict(zip(columns, row))
            for row in rows
        ]

        return {
            "success": True,
            "message": "Read-only SQL executed successfully.",
            "data": data
        }

    except Exception as error:

        # Step 9: Roll back any pending transaction
        if connection is not None:
            connection.rollback()

        return {
            "success": False,
            "message": f"Execution error: {error}",
            "data": []
        }

    finally:

        # Step 10: Close database connection
        if connection is not None:
            connection.close()