from database import get_connection


def get_tasks_by_user(user_id: int):
    connection = get_connection()

    try:
        tasks = connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchall()

        return [dict(task) for task in tasks]
    finally:
        connection.close()


def get_task_by_id(task_id: int, user_id: int):
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        ).fetchone()
    finally:
        connection.close()


def create_task(title: str, description: str, user_id: int):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, description, user_id)
            VALUES (?, ?, ?)
            """,
            (title, description, user_id)
        )

        connection.commit()

        return cursor.lastrowid
    finally:
        connection.close()
def update_task(
    task_id: int,
    title: str,
    description: str,
    completed: bool,
    user_id: int
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET title = ?,
                description = ?,
                completed = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                title,
                description,
                completed,
                task_id,
                user_id
            )
        )

        connection.commit()

        return cursor.rowcount
    finally:
        connection.close()
def delete_task(task_id: int, user_id: int):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        )

        connection.commit()

        return cursor.rowcount
    finally:
        connection.close()