from backend.database import get_connection


def save_query_history(
    user_question,
    generated_sql,
    success,
    message
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO query_history (
            user_question,
            generated_sql,
            success,
            message
        )
        VALUES (?, ?, ?, ?)
    """, (
        user_question,
        generated_sql,
        int(success),
        message
    ))

    connection.commit()
    connection.close()


def get_query_history():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            history_id,
            user_question,
            generated_sql,
            success,
            message,
            created_at
        FROM query_history
        ORDER BY history_id DESC
    """)

    rows = cursor.fetchall()
    connection.close()

    history = []

    for row in rows:
        history.append({
            "history_id": row[0],
            "user_question": row[1],
            "generated_sql": row[2],
            "success": bool(row[3]),
            "message": row[4],
            "created_at": row[5]
        })

    return history