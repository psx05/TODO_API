from flask_cors import CORS
from flask import Flask, request, jsonify
from database import init_db, get_todos, add_todo, update_todo, delete_todo

app = Flask(__name__)
CORS(app)


print("=" * 50)
print("🚀 Запуск TODO API с PostgreSQL")
print("=" * 50)

# Инициализируем базу
if init_db():
    print("✅ База данных готова")
else:
    print("❌ Ошибка базы данных")


@app.route('/')
def home():
    return jsonify({
        'message': 'TODO API работает!',
        'endpoints': {
            'GET /todos': 'Все задачи',
            'POST /todos': 'Создать задачу',
            'PUT /todos/<id>': 'Обновить задачу',
            'DELETE /todos/<id>': 'Удалить задачу'
        }
    })


@app.route('/todos', methods=['GET'])
def get_all_todos():
    todos = get_todos()
    return jsonify({
        'success': True,
        'count': len(todos),
        'todos': todos
    })


@app.route('/todos', methods=['POST'])
def create_todo():
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'error': 'Нет данных'}), 400

    title = data.get('title')
    if not title:
        return jsonify({'success': False, 'error': 'Нужен заголовок'}), 400

    description = data.get('description', '')

    todo_id = add_todo(title, description)
    if todo_id:
        return jsonify({
            'success': True,
            'message': 'Задача создана',
            'id': todo_id
        }), 201
    else:
        return jsonify({'success': False, 'error': 'Ошибка создания'}), 500


@app.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo_route(todo_id):
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'error': 'Нет данных'}), 400

    title = data.get('title')
    description = data.get('description')
    completed = data.get('completed')

    success = update_todo(todo_id, title, description, completed)

    if success:
        return jsonify({
            'success': True,
            'message': 'Задача обновлена'
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Ошибка обновления'
        }), 500


@app.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo_route(todo_id):
    success = delete_todo(todo_id)

    if success:
        return jsonify({
            'success': True,
            'message': 'Задача удалена'
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Ошибка удаления'
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'service': 'TODO API',
        'database': 'PostgreSQL'
    })


if __name__ == '__main__':
    print("\n🌐 API доступен по адресу: http://127.0.0.1:5000")
    print("📝 Документация: http://127.0.0.1:5000/")
    print("🩺 Проверка: http://127.0.0.1:5000/health")
    print("=" * 50)
    print("\n📌 Примеры запросов:")
    print("GET  /todos           - получить все задачи")
    print("POST /todos           - создать задачу")
    print("PUT  /todos/1         - обновить задачу с id=1")
    print("DELETE /todos/1       - удалить задачу с id=1")
    print("=" * 50)

    app.run(debug=True, host='127.0.0.1', port=5000)