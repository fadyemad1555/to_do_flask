from flask import Flask, request, jsonify
from flask_cors import CORS
import datetime

app = Flask(__name__)
CORS(app)

tasks = []
current_id = 1

# POST - إنشاء مهمة جديدة
@app.route("/api/tasks", methods=["POST"])
def create_task():
    global current_id
    data_task = request.json
    
    req = ["title", "description", "priority", "category"]
    for x in req:
        if x not in data_task:
            return jsonify({"status": "field"}), 400
    
    new_task = {
        "id": current_id,
        "title": data_task["title"],
        "description": data_task["description"],
        "completed": False,
        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "priority": data_task["priority"],
        "category": data_task["category"]
    }
    tasks.append(new_task)
    current_id += 1
    return jsonify(new_task)

# GET - عرض جميع المهام
@app.route("/api/tasks")
def get_all_tasks():
    return jsonify(tasks)

# GET - عرض مهمة محددة
@app.route("/api/tasks/<int:task_id>")
def get_one_task(task_id):
    for x in tasks:
        if x["id"] == task_id:
            return jsonify(x)
    return jsonify({"status": "not found"}), 404

# PUT - تحديث مهمة - تم التصحيح
@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data_task = request.json
    req = ["title", "description", "priority", "category"]
    
    for x in req:
        if x not in data_task:
            return jsonify({"status": "field"}), 400
    
    for task in tasks:
        if task["id"] == task_id:
            # ✅ الآن شامل جميع الحقول
            updated_task = {
                "id": task["id"],
                "title": data_task["title"],
                "description": data_task["description"],
                "completed": task.get("completed", False),  # ✅ احتفظ بقيمة completed
                "created_at": task["created_at"],  # ✅ احتفظ بتاريخ الإنشاء الأصلي
                "priority": data_task["priority"],
                "category": data_task["category"]
            }
            tasks[tasks.index(task)] = updated_task
            return jsonify({"status": "done", "task": updated_task})
    
    return jsonify({"status": "not found"}), 404

# DELETE - حذف مهمة
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return jsonify({"status": "done"})
    return jsonify({"status": "not found"}), 404

# GET - المهام المكتملة فقط
@app.route("/api/tasks/completed")
def get_completed_tasks():
    completed_tasks = [task for task in tasks if task.get("completed") == True]
    return jsonify(completed_tasks)

# GET - المهام pending فقط - تم التصحيح
@app.route("/api/tasks/pending")
def get_pending_tasks():
    pending_tasks = [task for task in tasks if task.get("completed") == False]
    return jsonify(pending_tasks)

# GET - المهام حسب الفئة
@app.route("/api/tasks/category/<category>")
def get_tasks_by_category(category):
    tasks_by_category = [task for task in tasks if task.get("category") == category]
    return jsonify(tasks_by_category)

# GET - المهام حسب الأولوية
@app.route("/api/tasks/priority/<priority>")
def get_tasks_by_priority(priority):
    tasks_by_priority = [task for task in tasks if task.get("priority") == priority]
    return jsonify(tasks_by_priority)
# إندبوينت إضافي: تبديل حالة completed
@app.route("/api/tasks/<int:task_id>/toggle", methods=["PATCH"])
def toggle_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = not task.get("completed", False)
            return jsonify({"status": "done", "completed": task["completed"]})
    return jsonify({"status": "not found"}), 404

if __name__ == "__main__":
    app.run(debug=True)