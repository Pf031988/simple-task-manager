from flask import Flask, jsonify, request, render_template
import uuid

app = Flask(__name__, template_folder='templates')

# --- BAZA DANYCH (List in-memory) ---
database = []

class TaskRepository:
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
        # W liscie obiekt aktualizuje sie przez referencje
        return task

    def delete(self, task_id):
        global database
        database = [t for t in database if t['id'] != task_id]

    # Metoda potrzebna do testow jednostkowych (czyszczenie bazy)
    def delete_all(self):
        global database
        database = []

# --- SERWIS (Logika biznesowa) ---
class TaskService:
    def __init__(self):
        self.repository = TaskRepository()

    def add_task(self, title, description):
        # Walidacja - tytul jest wymagany
        if not title:
            raise ValueError("Tytuł zadania jest wymagany!")
        
        # Tworzenie obiektu (DTO/Encja)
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
        task = self.repository.find_by_id(task_id)
        if task:
            task['isDone'] = True
            return self.repository.update(task)
        return None

    def remove_task(self, task_id):
        self.repository.delete(task_id)

# Singleton serwisu
task_service = TaskService()

# --- KONTROLERY (REST API) ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    # Pobranie wszystkich zadan (F2)
    tasks = task_service.get_all_tasks()
    return jsonify(tasks), 200

@app.route('/api/tasks', methods=['POST'])
def create_task():
    # Dodawanie nowego zadania (F1)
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
    # Oznaczanie jako wykonane (F3)
    result = task_service.complete_task(task_id)
    if result:
        return jsonify(result), 200
    return jsonify({"error": "Task not found"}), 404

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    # Usuwanie zadania (F4)
    task_service.remove_task(task_id)
    return jsonify({"message": "Deleted"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
