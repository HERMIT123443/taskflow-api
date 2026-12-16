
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

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            completed BOOLEAN DEFAULT FALSE
        )
    """)

    connection.commit()
    connection.close()
