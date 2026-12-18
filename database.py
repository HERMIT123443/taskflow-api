
import os
import sqlite3

DATABASE_NAME = "tasks.db"


def get_connection():
    database_name = os.getenv(
        "TASKFLOW_DATABASE",
        DATABASE_NAME
    )

    connection = sqlite3.connect(database_name)
    connection.row_factory = sqlite3.Row

    return connection


def init_database():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                hashed_password TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                completed BOOLEAN DEFAULT FALSE,
                user_id INTEGER REFERENCES users(id)
            )
        """)

        columns = connection.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

        if "user_id" not in column_names:
            connection.execute("""
                ALTER TABLE tasks
                ADD COLUMN user_id INTEGER REFERENCES users(id)
            """)

        connection.commit()

    finally:
        connection.close()
