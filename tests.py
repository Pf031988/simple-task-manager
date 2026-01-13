import unittest
from app import task_service

class TestTaskService(unittest.TestCase):
    
    def setUp(self):
        # Uruchamia sie przed kazdym testem - czysci liste zadan
        task_service.repository.delete_all() 

    def test_add_task_success(self):
        # Test T1: Sprawdzenie czy mozna dodac poprawne zadanie
        task = task_service.add_task("Kupić mleko", "Opis")
        
        self.assertIsNotNone(task['id'])
        self.assertEqual(task['title'], "Kupić mleko")
        self.assertFalse(task['isDone'])

    def test_add_task_no_title(self):
        # Test T2: Sprawdzenie walidacji (brak tytulu)
        with self.assertRaises(ValueError):
            task_service.add_task("", "Opis bez tytułu")

    def test_complete_task(self):
        # Test T4: Zmiana statusu na wykonane
        task = task_service.add_task("Zadanie testowe", "")
        task_id = task['id']
        
        updated_task = task_service.complete_task(task_id)
        
        self.assertTrue(updated_task['isDone'])

    def test_delete_task(self):
        # Test usuwania zadania
        task = task_service.add_task("Do usunięcia", "")
        task_id = task['id']
        
        task_service.remove_task(task_id)
        
        # Lista powinna byc pusta po usunieciu
        all_tasks = task_service.get_all_tasks()
        self.assertEqual(len(all_tasks), 0)

if __name__ == '__main__':
    unittest.main()