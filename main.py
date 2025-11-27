from flask import Flask, request, jsonify
from flask_cors import CORS
import datetime
import sqlite3

app = Flask(__name__)
CORS(app)

# Database configuration
DATABASE = 'tasks.db'

def get_db():
    """Create database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Returns rows as dictionaries
    return conn

def init_db():
    """Initialize database and create tasks table"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            priority TEXT NOT NULL,
            category TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

def dict_from_row(row):
    """Convert sqlite3.Row to dictionary"""
    return {
        'id': row['id'],
        'title': row['title'],
        'description': row['description'],
        'completed': bool(row['completed']),
        'created_at': row['created_at'],
        'priority': row['priority'],
        'category': row['category']
    }

# POST - إنشاء مهمة جديدة
@app.route("/api/tasks", methods=["POST"])
def create_task():
    data_task = request.json
    req = ["title", "description", "priority", "category"]
    
    for x in req:
        if x not in data_task:
            return jsonify({"status": "field"}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    created_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        INSERT INTO tasks (title, description, completed, created_at, priority, category)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data_task["title"],
        data_task["description"],
        0,
        created_at,
        data_task["priority"],
        data_task["category"]
    ))
    
    conn.commit()
    task_id = cursor.lastrowid
    
    new_task = {
        "id": task_id,
        "title": data_task["title"],
        "description": data_task["description"],
        "completed": False,
        "created_at": created_at,
        "priority": data_task["priority"],
        "category": data_task["category"]
    }
    
    conn.close()
    return jsonify(new_task), 201

# GET - عرض جميع المهام
@app.route("/api/tasks")
def get_all_tasks():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks')
    rows = cursor.fetchall()
    conn.close()
    
    tasks = [dict_from_row(row) for row in rows]
    return jsonify(tasks)

# GET - عرض مهمة محددة
@app.route("/api/tasks/<int:task_id>")
def get_one_task(task_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return jsonify(dict_from_row(row))
    return jsonify({"status": "not found"}), 404

# PUT - تحديث مهمة
@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data_task = request.json
    req = ["title", "description", "priority", "category"]
    
    for x in req:
        if x not in data_task:
            return jsonify({"status": "field"}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if task exists
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return jsonify({"status": "not found"}), 404
    
    # Update task
    cursor.execute('''
        UPDATE tasks 
        SET title = ?, description = ?, priority = ?, category = ?
        WHERE id = ?
    ''', (
        data_task["title"],
        data_task["description"],
        data_task["priority"],
        data_task["category"],
        task_id
    ))
    
    conn.commit()
    
    # Get updated task
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    updated_row = cursor.fetchone()
    conn.close()
    
    updated_task = dict_from_row(updated_row)
    return jsonify({"status": "done", "task": updated_task})

# DELETE - حذف مهمة
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return jsonify({"status": "not found"}), 404
    
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    
    return jsonify({"status": "done"})

# GET - المهام المكتملة فقط
@app.route("/api/tasks/completed")
def get_completed_tasks():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE completed = 1')
    rows = cursor.fetchall()
    conn.close()
    
    completed_tasks = [dict_from_row(row) for row in rows]
    return jsonify(completed_tasks)

# GET - المهام pending فقط
@app.route("/api/tasks/pending")
def get_pending_tasks():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE completed = 0')
    rows = cursor.fetchall()
    conn.close()
    
    pending_tasks = [dict_from_row(row) for row in rows]
    return jsonify(pending_tasks)

# GET - المهام حسب الفئة
@app.route("/api/tasks/category/<category>")
def get_tasks_by_category(category):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE category = ?', (category,))
    rows = cursor.fetchall()
    conn.close()
    
    tasks_by_category = [dict_from_row(row) for row in rows]
    return jsonify(tasks_by_category)

# GET - المهام حسب الأولوية
@app.route("/api/tasks/priority/<priority>")
def get_tasks_by_priority(priority):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE priority = ?', (priority,))
    rows = cursor.fetchall()
    conn.close()
    
    tasks_by_priority = [dict_from_row(row) for row in rows]
    return jsonify(tasks_by_priority)

# PATCH - تبديل حالة completed
@app.route("/api/tasks/<int:task_id>/toggle", methods=["PATCH"])
def toggle_task(task_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return jsonify({"status": "not found"}), 404
    
    new_completed = 0 if row['completed'] else 1
    cursor.execute('UPDATE tasks SET completed = ? WHERE id = ?', (new_completed, task_id))
    conn.commit()
    conn.close()
    
    return jsonify({"status": "done", "completed": bool(new_completed)})

if __name__ == "__main__":
    app.run(debug=True)