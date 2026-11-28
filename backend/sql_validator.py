import re
import sqlglot
from sqlglot import exp


def clean_sql(sql_query):
    """
    Removes Markdown code fences from generated SQL.
    """

    sql_query = sql_query.strip()

    sql_query = re.sub(
        r"^```[a-zA-Z0-9_+-]*\s*",
        "",
        sql_query
    )

    sql_query = re.sub(
        r"\s*```$",
        "",
        sql_query
    )

    return sql_query.strip()


def validate_sql(sql_query):

    # Clean generated SQL
    sql_query = clean_sql(sql_query)

    # Reject empty queries
    if not sql_query:
        return {
            "valid": False,
            "message": "SQL query cannot be empty.",
            "sql": sql_query
        }

    # Reject AI fallback responses
    fallback_messages = [
        "unable to answer from available database schema",
        "cannot answer from available database schema",
        "unable to generate sql",
        "cannot generate sql",
        "invalid_request"
    ]

    lower_sql = sql_query.lower()

    for fallback_message in fallback_messages:

        if fallback_message in lower_sql:

            return {
                "valid": False,
                "message": (
                    "The AI could not generate a valid SQL query "
                    "for this question."
                ),
                "sql": ""
            }

    # Reject multiple SQL statements
    query_without_final_semicolon = (
        sql_query.rstrip(";").strip()
    )

    if ";" in query_without_final_semicolon:

        return {
            "valid": False,
            "message": "Multiple SQL statements are not allowed.",
            "sql": sql_query
        }

    try:

        # Parse SQL using SQLite dialect
        parsed_query = sqlglot.parse_one(
            sql_query,
            dialect="sqlite"
        )

        # Allow only SELECT statements
        if not isinstance(parsed_query, exp.Select):

            return {
                "valid": False,
                "message": "Only SELECT queries are allowed.",
                "sql": sql_query
            }

        return {
            "valid": True,
            "message": "SQL query is valid.",
            "sql": sql_query
        }

    except Exception as error:

        return {
            "valid": False,
            "message": f"Invalid SQL: {error}",
            "sql": sql_query
        }