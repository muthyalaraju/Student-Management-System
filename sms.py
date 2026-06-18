import sqlite3
import random

DB_NAME = "student_management.db"

def check_duplicates_with_list(existing_students_list, new_enrollments):
    """
    Checks for duplicates using a Python List.
    Time Complexity: O(n) per lookup because it scans the list linearly.
    """
    unique_to_enroll = []
    duplicates_found = 0
    
    for student_id in new_enrollments:
        # 'in' operator on a list takes O(n) time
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

# Quick sanity check with dummy data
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
