from pathlib import Path
import sqlite3


# Project root folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "school.db"


def get_connection():
    """
    Creates a connection to the SQLite database.
    """
    DATA_DIR.mkdir(exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    # Allows SQLite to enforce foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables():
    """
    Creates all required database tables.
    """
    connection = get_connection()

    cursor = connection.cursor()

    # Departments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            department_id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT NOT NULL UNIQUE
        )
    """)

    # Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            department_id INTEGER NOT NULL,
            FOREIGN KEY (department_id)
                REFERENCES departments(department_id)
        )
    """)

    # Marks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            mark_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            marks INTEGER NOT NULL,
            FOREIGN KEY (student_id)
                REFERENCES students(student_id)
        )
    """)

    connection.commit()
    connection.close()

    print("Database tables created successfully.")

def insert_sample_data():
    """
    Inserts sample departments, students, and marks.
    """
    connection = get_connection()

    cursor = connection.cursor()

    # Insert departments
    cursor.executemany("""
        INSERT OR IGNORE INTO departments
        (department_name)
        VALUES (?)
    """, [
        ("AI&DS",),
        ("CSE",),
        ("ECE",)
    ])

    # Insert students
    cursor.executemany("""
        INSERT OR IGNORE INTO students
        (name, email, department_id)
        VALUES (?, ?, ?)
    """, [
        ("Arun", "arun@example.com", 1),
        ("Bala", "bala@example.com", 2),
        ("Kumar", "kumar@example.com", 1),
        ("Priya", "priya@example.com", 3),
        ("Ravi", "ravi@example.com", 2)
    ])

    # Insert marks
    cursor.executemany("""
        INSERT INTO marks
        (student_id, subject, marks)
        SELECT ?, ?, ?
        WHERE NOT EXISTS (
            SELECT 1
            FROM marks
            WHERE student_id = ?
            AND subject = ?
        )
    """, [
        (1, "Python", 85, 1, "Python"),
        (1, "SQL", 90, 1, "SQL"),
        (2, "Python", 72, 2, "Python"),
        (2, "SQL", 78, 2, "SQL"),
        (3, "Python", 91, 3, "Python"),
        (3, "SQL", 88, 3, "SQL"),
        (4, "Python", 65, 4, "Python"),
        (4, "SQL", 70, 4, "SQL"),
        (5, "Python", 80, 5, "Python"),
        (5, "SQL", 82, 5, "SQL")
    ])

    connection.commit()
    connection.close()

    print("Sample data inserted successfully.")

def create_query_history_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS query_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_question TEXT NOT NULL,
            generated_sql TEXT NOT NULL,
            success INTEGER NOT NULL,
            message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    print("Query history table created successfully.")
if __name__ == "__main__":
    create_tables()
    insert_sample_data()
    create_query_history_table() 