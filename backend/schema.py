from backend.database import get_connection


def get_database_schema():
    """
    Read all tables and their columns from the SQLite database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = cursor.fetchall()

        schema_parts = []

        for table in tables:

            table_name = table[0]

            cursor.execute(
                f'PRAGMA table_info("{table_name}")'
            )

            columns = cursor.fetchall()

            schema_parts.append(
                f"Table: {table_name}"
            )

            for column in columns:

                column_name = column[1]
                data_type = column[2]

                schema_parts.append(
                    f"  - {column_name}: {data_type}"
                )

            schema_parts.append("")

        return "\n".join(schema_parts)

    finally:
        connection.close()


def schema_to_text(schema=None):
    """
    Compatibility function for the existing prompt.py file.

    If no schema is provided, automatically read the latest
    database schema.
    """

    if schema is None:
        schema = get_database_schema()

    return schema