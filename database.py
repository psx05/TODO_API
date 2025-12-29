import psycopg2


def create_database():
    """Создает базу данных если её нет"""
    try:
        # Подключаемся к стандартной базе postgres
        conn = psycopg2.connect(
            host="localhost",
            database="postgres",
            user="postgres",
            password="postgres"
        )
        conn.autocommit = True  # Важно для создания базы
        cur = conn.cursor()

        # Проверяем существует ли база
        cur.execute("SELECT 1 FROM pg_database WHERE datname = 'todo_db'")
        exists = cur.fetchone()

        if not exists:
            cur.execute("CREATE DATABASE todo_db")
            print("✅ База данных 'todo_db' создана")

        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Ошибка при создании базы: {e}")
        return False


def get_connection():
    """Подключение к базе данных"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="todo_db",
            user="postgres",
            password="postgres"
        )
        return conn
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        # Пробуем создать базу и подключиться снова
        if create_database():
            return get_connection()
        return None


def init_db():
    """Инициализация базы данных"""
    conn = None
    try:
        conn = get_connection()
        if not conn:
            return False

        cur = conn.cursor()

        # Создаем таблицу
        cur.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        cur.close()
        print("✅ Таблица 'todos' создана")
        return True

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False
    finally:
        if conn:
            conn.close()


def get_todos():
    """Получить все задачи"""
    conn = None
    try:
        conn = get_connection()
        if not conn:
            return []

        cur = conn.cursor()
        cur.execute("SELECT * FROM todos ORDER BY created_at DESC")
        todos = cur.fetchall()
        cur.close()

        # Преобразуем в список словарей
        result = []
        for todo in todos:
            result.append({
                'id': todo[0],
                'title': todo[1],
                'description': todo[2],
                'completed': todo[3],
                'created_at': str(todo[4]) if todo[4] else None
            })
        return result

    except Exception as e:
        print(f"❌ Ошибка при получении задач: {e}")
        return []
    finally:
        if conn:
            conn.close()


def add_todo(title, description=None):
    """Добавить задачу"""
    conn = None
    try:
        conn = get_connection()
        if not conn:
            return None

        cur = conn.cursor()
        cur.execute(
            "INSERT INTO todos (title, description) VALUES (%s, %s) RETURNING id",
            (title, description)
        )
        todo_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        return todo_id

    except Exception as e:
        print(f"❌ Ошибка при добавлении задачи: {e}")
        return None
    finally:
        if conn:
            conn.close()


def update_todo(todo_id, title=None, description=None, completed=None):
    """Обновить задачу"""
    conn = None
    try:
        conn = get_connection()
        if not conn:
            return False

        cur = conn.cursor()

        updates = []
        values = []

        if title is not None:
            updates.append("title = %s")
            values.append(title)
        if description is not None:
            updates.append("description = %s")
            values.append(description)
        if completed is not None:
            updates.append("completed = %s")
            values.append(completed)

        if updates:
            values.append(todo_id)
            query = f"UPDATE todos SET {', '.join(updates)} WHERE id = %s"
            cur.execute(query, values)
            conn.commit()
            cur.close()
            return True

        cur.close()
        return False

    except Exception as e:
        print(f"❌ Ошибка при обновлении задачи: {e}")
        return False
    finally:
        if conn:
            conn.close()


def delete_todo(todo_id):
    """Удалить задачу"""
    conn = None
    try:
        conn = get_connection()
        if not conn:
            return False

        cur = conn.cursor()
        cur.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
        conn.commit()
        cur.close()
        return True

    except Exception as e:
        print(f"❌ Ошибка при удалении задачи: {e}")
        return False
    finally:
        if conn:
            conn.close()