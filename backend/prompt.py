from backend.schema import (
    get_database_schema,
    schema_to_text
)


def build_sql_prompt(user_question):

    # Get database schema
    database_schema = get_database_schema()

    # Convert schema into readable text
    schema_text = schema_to_text(database_schema)

    # Create SQL generation prompt
    prompt = f"""
You are an expert SQLite SQL query generator.

Your task is to convert the user's natural-language
question into a valid SQLite SELECT query.

DATABASE SCHEMA:
{schema_text}

RULES:
1. Use only tables and columns present in the database schema.
2. Generate valid SQLite SQL.
3. Use JOIN when tables are related.
4. Return ONLY the SQL query.
5. Do NOT use markdown code blocks.
6. Do NOT include explanations.
7. Generate only SELECT queries.
8. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, REPLACE, or any other data-modifying statement.
9. Never modify the database.
10. If the user requests a data-modifying operation,
    return exactly:
    INVALID_REQUEST
11. If the requested information cannot be obtained
    from the provided database schema, return exactly:
    INVALID_REQUEST
12. Do not put error messages inside SQL.
13. Do not generate fake SELECT queries.
14. Do not generate multiple SQL statements.

USER QUESTION:
{user_question}
"""

    return prompt


if __name__ == "__main__":

    question = (
        "Show all students who scored more than 80 in Python."
    )

    prompt = build_sql_prompt(question)

    print("\nGenerated Prompt:")
    print(prompt)