from database import get_connection


def get_user_by_email(email: str):
    connection = get_connection()

    try:
        return connection.execute(
            "SELECT id, email, hashed_password FROM users WHERE email = ?",
            (email,)
        ).fetchone()
    finally:
        connection.close()


def get_user_by_id(user_id: int):
    connection = get_connection()

    try:
        return connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()
    finally:
        connection.close()
def create_user(email: str, hashed_password: str):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (email, hashed_password)
            VALUES (?, ?)
            """,
            (email, hashed_password)
        )

        connection.commit()

        return cursor.lastrowid
    finally:
        connection.close()