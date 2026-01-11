from flask import Flask, jsonify, request, render_template
import uuid

app = Flask(__name__, template_folder='templates')

# --- WARSTWA DANYCH (REPOSITORY) ---
database = []

class TaskRepository:
    """Odpowiada za bezpośrednie operacje na danych (symulacja bazy in-memory)."""
    
    def save(self, task):
        database.append(task)
        return task

    def find_all(self):
        return database

    def find_by_id(self, task_id):
        for task in database:
            if task['id'] == task_id:
                return task
        return None

    def update(self, task):
        return task

    def delete(self, task_id):
        global database
        database = [t for t in database if t['id'] != task_id]

# --- WARSTWA LOGIKI BIZNESOWEJ (SERVICE) ---
class TaskService:
    """Zawiera logikę biznesową i walidację danych."""
    
    def __init__(self):
        self.repository = TaskRepository()

    def add_task(self, title, description):
        """Waliduje dane wejściowe i tworzy nowe zadanie z unikalnym ID."""
        if not title:
            raise ValueError("Tytuł zadania jest wymagany!")
        
        new_task = {
            'id': str(uuid.uuid4()),
            'title': title,
            'description': description,
            'isDone': False
        }
        return self.repository.save(new_task)

    def get_all_tasks(self):
        return self.repository.find_all()
    
    def complete_task(self, task_id):
        """Zmienia status zadania na wykonane."""
        task = self.repository.find_by_id(task_id)
        if task:
            task['isDone'] = True
            return self.repository.update(task)
        return None

    def remove_task(self, task_id):
        self.repository.delete(task_id)

# Inicjalizacja serwisu
task_service = TaskService()

# --- WARSTWA PREZENTACJI / API (CONTROLLER) ---

@app.route('/')
def index():
    """Serwuje widok strony głównej (Frontend)."""
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Endpoint zwracający listę wszystkich zadań."""
    tasks = task_service.get_all_tasks()
    return jsonify(tasks), 200

@app.route('/api/tasks', methods=['POST'])
def create_task():
    """Endpoint do tworzenia nowego zadania."""
    data = request.get_json()
    try:
        title = data.get('title')
        description = data.get('description')
        task = task_service.add_task(title, description)
        return jsonify(task), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/tasks/<task_id>/complete', methods=['PATCH'])
def complete_task(task_id):
    """Endpoint do oznaczania zadania jako wykonane."""
    result = task_service.complete_task(task_id)
    if result:
        return jsonify(result), 200
    return jsonify({"error": "Task not found"}), 404

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Endpoint do usuwania zadania."""
    task_service.remove_task(task_id)
    return jsonify({"message": "Deleted"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)