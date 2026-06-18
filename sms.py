import sqlite3
import random
import time

DB_NAME = "student_management.db"

def check_duplicates_with_list(existing_students_list, new_enrollments):
    """
    Checks for duplicates using a Python List.
    Time Complexity: O(n) per lookup because it scans the list linearly.
    """
    unique_to_enroll = []
    duplicates_found = 0
    
    for student_id in new_enrollments:
        if student_id in existing_students_list:
            duplicates_found += 1
        else:
            unique_to_enroll.append(student_id)
            
    return unique_to_enroll, duplicates_found

def check_duplicates_with_set(existing_students_set, new_enrollments):
    """                                                                                                                                                                    
    Checks for duplicates using a Python Set.
    Time Complexity: O(1) per lookup due to hashing.
    """
    unique_to_enroll = []                                                                    
    duplicates_found = 0
    
    for student_id in new_enrollments:
        # 'in' operator on a set takes O(1) time
        if student_id in existing_students_set:
            duplicates_found += 1
        else:
            unique_to_enroll.append(student_id)
            
    return unique_to_enroll, duplicates_found

mock_existing = [1001, 1002, 1003]
mock_existing_set = {1001, 1002, 1003}
mock_new = [1003, 1004, 1005]

print("List Check:", check_duplicates_with_list(mock_existing, mock_new))
print("Set Check:", check_duplicates_with_set(mock_existing_set, mock_new))

def init_database():
    """Creates the student table if it doesn't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY,
            status TEXT DEFAULT 'Enrolled'
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

def seed_database(num_students=50000):
    """Seeds the database with a massive number of initial unique student IDs."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students")

    start_id = 100000
    student_data = [(start_id + i, 'Enrolled') for i in range(num_students)]
    
    cursor.executemany("INSERT OR IGNORE INTO students (student_id, status) VALUES (?, ?)", student_data)
    conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]
    conn.close()
    print(f"Database seeded with {count} initial students.")

init_database()
seed_database(50000)

def load_existing_students():
    """
    Loads all student IDs from DB into memory once.
    Returns both a List and a Set for Team Member 1 to use in the time test.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT student_id FROM students")
    
    records = cursor.fetchall()
    conn.close()
    
    existing_list = [row[0] for row in records]
    existing_set = set(existing_list)
    
    return existing_list, existing_set

def save_new_students(unique_student_ids):
    """Saves the final, verified unique student IDs back to the SQLite DB."""
    if not unique_student_ids:
        print("No new unique students to save.")
        return
        
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    prepare_data = [(student_id, 'Enrolled') for student_id in unique_student_ids]
    cursor.executemany("INSERT INTO students (student_id, status) VALUES (?, ?)", prepare_data)
    
    conn.commit()
    conn.close()
    print(f"Successfully saved {len(unique_student_ids)} new students to the database.")

def run_enrollment_experiment(num_new_inputs=5000, duplicate_percentage=40):
    """
    Simulates a frontend submission, runs both algorithms, 
    tracks performance, and updates the database.
    """
    existing_list, existing_set = load_existing_students()
    
    num_duplicates = int(num_new_inputs * (duplicate_percentage / 100))
    num_uniques = num_new_inputs - num_duplicates
    
    mock_duplicates = random.sample(existing_list, min(num_duplicates, len(existing_list)))
    max_current_id = max(existing_list) if existing_list else 100000
    mock_uniques = list(range(max_current_id + 1, max_current_id + 1 + num_uniques))
    
    incoming_data = mock_duplicates + mock_uniques
    random.shuffle(incoming_data) # Mix them up
    
    start_time = time.perf_counter()
    unique_list, dup_list = check_duplicates_with_list(existing_list, incoming_data)
    list_elapsed_time = time.perf_counter() - start_time

    start_time = time.perf_counter()
    unique_set, dup_set = check_duplicates_with_set(existing_set, incoming_data)
    set_elapsed_time = time.perf_counter() - start_time
    
    save_new_students(unique_set)
    
    metrics = {
        "total_processed": len(incoming_data),
        "duplicates_rejected": dup_set,
        "new_enrolled": len(unique_set),
        "list_time_seconds": list_elapsed_time,
        "set_time_seconds": set_set_time := set_elapsed_time,
        "speedup_factor": list_elapsed_time / max(set_elapsed_time, 1e-9)
    }
    
    return metrics

results = run_enrollment_experiment(num_new_inputs=10000, duplicate_percentage=50)
print("\n--- EXPERIMENT RESULTS FOR FRONTEND UI ---")
for key, value in results.items():
    print(f"{key}: {value}")
