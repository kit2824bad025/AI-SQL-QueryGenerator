import re
import sqlite3

from backend.database import get_connection


ALLOWED_DATA_TYPES = {
    "TEXT",
    "INTEGER",
    "REAL"
}


def validate_identifier(name, field_name):
    """
    Validates table and column names.
    Allows letters, numbers, and underscores.
    The name must start with a letter or underscore.
    """

    if not isinstance(name, str):
        raise ValueError(f"{field_name} must be a string.")

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(
            f"Invalid {field_name}: {name}. "
            "Use only letters, numbers, and underscores."
        )

    return name


def validate_data_type(data_type):
    """
    Allows only safe SQLite data types.
    """

    data_type = data_type.upper().strip()

    if data_type not in ALLOWED_DATA_TYPES:
        raise ValueError(
            f"Unsupported data type: {data_type}. "
            "Allowed types: TEXT, INTEGER, REAL."
        )

    return data_type


def create_user_table(table_name, columns, rows):
    """
    Creates a user-defined table and inserts its records.
    """

    table_name = validate_identifier(
        table_name,
        "table name"
    )

    if not columns:
        raise ValueError("At least one column is required.")

    if not isinstance(rows, list):
        raise ValueError("Rows must be a list.")

    validated_columns = []
    column_names = set()

    for column in columns:
        column_name = validate_identifier(
            column["name"],
            "column name"
        )

        if column_name.lower() in column_names:
            raise ValueError(
                f"Duplicate column name: {column_name}"
            )

        column_names.add(column_name.lower())

        data_type = validate_data_type(
            column["data_type"]
        )

        validated_columns.append(
            (column_name, data_type)
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Check whether the table already exists
        cursor.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = ?
            """,
            (table_name,)
        )

        if cursor.fetchone():
            raise ValueError(
                f"Table '{table_name}' already exists."
            )

        # Create table
        column_sql = ", ".join(
            f'"{name}" {data_type}'
            for name, data_type in validated_columns
        )

        create_sql = (
            f'CREATE TABLE "{table_name}" '
            f'({column_sql})'
        )

        cursor.execute(create_sql)

        # Insert rows
        if rows:
            expected_columns = [
                name for name, data_type in validated_columns
            ]

            placeholders = ", ".join(
                ["?"] * len(expected_columns)
            )

            quoted_columns = ", ".join(
                f'"{name}"'
                for name in expected_columns
            )

            insert_sql = (
                f'INSERT INTO "{table_name}" '
                f'({quoted_columns}) '
                f'VALUES ({placeholders})'
            )

            values = []

            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError(
                        "Each row must be an object."
                    )

                if set(row.keys()) != set(expected_columns):
                    raise ValueError(
                        "Each row must contain exactly "
                        "the defined column names."
                    )

                values.append(
                    tuple(row[column] for column in expected_columns)
                )

            cursor.executemany(insert_sql, values)

        connection.commit()

        return {
            "success": True,
            "message": (
                f"Table '{table_name}' created successfully."
            ),
            "table_name": table_name,
            "inserted_rows": len(rows)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close() 

import re

from backend.database import get_connection


PROTECTED_TABLES = {
    "departments",
    "students",
    "marks",
    "query_history"
}


def validate_table_name(table_name):
    if not isinstance(table_name, str):
        raise ValueError("Table name must be a string.")

    if not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*",
        table_name
    ):
        raise ValueError(
            "Invalid table name. Use letters, numbers and underscores."
        )

    return table_name


def check_user_table(table_name):
    table_name = validate_table_name(table_name)

    if table_name.lower() in PROTECTED_TABLES:
        raise ValueError(
            f"'{table_name}' is a protected system table."
        )

    return table_name


def table_exists(table_name):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT 1
            FROM sqlite_master
            WHERE type = 'table'
            AND name = ?
        """, (table_name,))

        return cursor.fetchone() is not None

    finally:
        connection.close()


def drop_user_table(table_name):
    table_name = check_user_table(table_name)

    if not table_exists(table_name):
        raise ValueError(
            f"Table '{table_name}' does not exist."
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        safe_name = table_name.replace('"', '""')

        cursor.execute(
            f'DROP TABLE "{safe_name}"'
        )

        connection.commit()

        return {
            "success": True,
            "message": f"Table '{table_name}' dropped successfully."
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def rename_user_table(old_name, new_name):
    old_name = check_user_table(old_name)
    new_name = check_user_table(new_name)

    if not table_exists(old_name):
        raise ValueError(
            f"Table '{old_name}' does not exist."
        )

    if table_exists(new_name):
        raise ValueError(
            f"Table '{new_name}' already exists."
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        safe_old_name = old_name.replace('"', '""')
        safe_new_name = new_name.replace('"', '""')

        cursor.execute(
            f'ALTER TABLE "{safe_old_name}" '
            f'RENAME TO "{safe_new_name}"'
        )

        connection.commit()

        return {
            "success": True,
            "message": (
                f"Table '{old_name}' renamed "
                f"to '{new_name}'."
            )
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()