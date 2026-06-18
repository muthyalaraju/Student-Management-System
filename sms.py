import sqlite3
import random
import time
import pandas as pd
import streamlit as st

# Configuration
DB_NAME = "student_management.db"

# =========================================================================
# BACKEND COMPONENT (Team Member 2 Logic)
# =========================================================================

def check_duplicates_with_list(existing_students_list, new_enrollments):
    """Checks duplicates linearly using a Python List. Complexity: O(n)"""
    unique_to_enroll = []
    duplicates_found = 0
    for student_id in new_enrollments:
        if student_id in existing_students_list:  # O(n) linear scan
            duplicates_found += 1
        else:
            unique_to_enroll.append(student_id)
    return unique_to_enroll, duplicates_found


def check_duplicates_with_set(existing_students_set, new_enrollments):
    """Checks duplicates using an optimized Python Set hash-lookup. Complexity: O(1)"""
    unique_to_enroll = []
    duplicates_found = 0
    for student_id in new_enrollments:
        if student_id in existing_students_set:  # O(1) hash check
            duplicates_found += 1
        else:
            unique_to_enroll.append(student_id)
    return unique_to_enroll, duplicates_found


def init_database():
    """Initializes the local SQLite relational database framework."""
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


def seed_database(num_students):
    """Resets and seeds the database with baseline unique student records."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students")
    
    start_id = 100000
    student_data = [(start_id + i, 'Enrolled') for i in range(num_students)]
    
    cursor.executemany("INSERT OR IGNORE INTO students (student_id, status) VALUES (?, ?)", student_data)
    conn.commit()
    conn.close()


def load_existing_students():
    """Extracts existing student populations into List and Set cache structures."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT student_id FROM students")
    records = cursor.fetchall()
    conn.close()
    
    existing_list = [row[0] for row in records]
    existing_set = set(existing_list)
    return existing_list, existing_set


def save_new_students(unique_student_ids):
    """Commits unique clean data results natively into SQLite persistent storage."""
    if not unique_student_ids:
        return
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    prepare_data = [(student_id, 'Enrolled') for student_id in unique_student_ids]
    cursor.executemany("INSERT INTO students (student_id, status) VALUES (?, ?)", prepare_data)
    conn.commit()
    conn.close()


def run_enrollment_experiment(num_new_inputs, duplicate_percentage):
    """Executes structural comparative analysis on ingestion dataset speeds."""
    existing_list, existing_set = load_existing_students()
    
    # Mathematical data synthesis matching configuration parameters
    num_duplicates = int(num_new_inputs * (duplicate_percentage / 100))
    num_uniques = num_new_inputs - num_duplicates
    
    if len(existing_list) > 0:
        mock_duplicates = random.choices(existing_list, k=num_duplicates)
    else:
        mock_duplicates = []
        num_uniques = num_new_inputs
        
    max_current_id = max(existing_list) if existing_list else 100000
    mock_uniques = list(range(max_current_id + 1, max_current_id + 1 + num_uniques))
    
    incoming_data = mock_duplicates + mock_uniques
    random.shuffle(incoming_data)
    
    # Time Metric tracking for List Lookup Complexity O(n)
    start_time = time.perf_counter()
    _, dup_list = check_duplicates_with_list(existing_list, incoming_data)
    list_elapsed_time = time.perf_counter() - start_time
    
    # Time Metric tracking for Set Lookup Complexity O(1)
    start_time = time.perf_counter()
    unique_set, dup_set = check_duplicates_with_set(existing_set, incoming_data)
    set_elapsed_time = time.perf_counter() - start_time
    
    # Save results to disk
    save_new_students(unique_set)
    
    return {
        "total_processed": len(incoming_data),
        "duplicates_rejected": dup_set,
        "new_enrolled": len(unique_set),
        "list_time_seconds": list_elapsed_time,
        "set_time_seconds": set_elapsed_time,
        "speedup_factor": list_elapsed_time / max(set_elapsed_time, 1e-9)
    }


# =========================================================================
# FRONTEND COMPONENT (Team Member 1 Streamlit Dashboard)
# =========================================================================

# Ensure database structure framework exists immediately on setup execution
init_database()

# Title banner and description guidelines
st.set_page_config(page_title="Algorithm Profiler", layout="wide")
st.title("🎓 Student Management System: Time Complexity Analyzer")
st.markdown("This interactive interface benchmarks the data execution speeds between a **Python List $O(n)$** and a **Python Set $O(1)$** handling lookups over big data.")

# Sidebar Controls for Setting Simulation Constraints
st.sidebar.header("🛠️ Simulation Control Hub")

# Step 1 Parameters: Initial Database Population
st.sidebar.subheader("1. Database Population")
initial_db_size = st.sidebar.slider("Existing Student database scale:", 1000, 100000, 20000, step=5000)

if st.sidebar.button("Re-Seed & Initialize DB"):
    with st.spinner("Seeding database values..."):
        seed_database(initial_db_size)
    st.sidebar.success(f"Database setup complete with {initial_db_size} students!")

# Step 2 Parameters: Frontend Input Generation Stream
st.sidebar.subheader("2. Enrollment Batch Stream")
batch_input_size = st.sidebar.number_input("New incoming Student ID submission quantity:", min_value=100, max_value=20000, value=5000, step=500)
duplicate_rate = st.sidebar.slider("Intentional structural duplicate percentage (%):", 0, 100, 40)

# Fetch current total size of the persistent system profile
try:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM students")
    current_db_total = cur.fetchone()[0]
    conn.close()
except:
    current_db_total = 0

st.sidebar.metric(label="Current DB Registry Records Status", value=f"{current_db_total:,} rows")

# Central Interactive Workspace execution block trigger
if st.button("🚀 Run Enrollment Duplication Check Performance Benchmark"):
    
    # Fail-safe check to guarantee the DB has data structures to query
    if current_db_total == 0:
        seed_database(initial_db_size)
        current_db_total = initial_db_size

    with st.spinner("Processing execution matrices and profiling algorithmic workflows..."):
        results = run_enrollment_experiment(batch_input_size, duplicate_rate)
        
    # High-level Operational Output Cards
    st.header("📊 Operational Ingestion Metrics")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Scanned Submissions Total", value=f"{results['total_processed']:,}")
    with col2:
        st.metric(label="Duplicates Blocked (Rejected)", value=f"{results['duplicates_rejected']:,}")
    with col3:
        st.metric(label="Unique Ingestions Saved to SQLite DB", value=f"{results['new_enrolled']:,}")
        
    # Algorithmic Benchmarking Time Metrics Display Layout
    st.header("⏱️ Algorithmic Execution Time Comparison")
    
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        st.subheader("Performance Summary Data Matrix")
        st.write(f"**Python List Linear Search ($O(n)$):** `{results['list_time_seconds']:.6f}` seconds")
        st.write(f"**Python Set Hashing Lookup ($O(1)$):** `{results['set_time_seconds']:.6f}` seconds")
        
        # Performance highlighting indicator container alert
        st.info(f"💡 **Analysis Verdict:** Hashed Sets executed approximately **{results['speedup_factor']:.2f}x faster** than linear arrays at this database configuration capacity scale.")

    with col_right:
        # Construct and render clear visualization data mapping comparisons natively
        chart_data = pd.DataFrame({
            "Algorithmic Approach": ["List Ingest O(n)", "Set Ingest O(1)"],
            "Time Elapsed (Seconds)": [results['list_time_seconds'], results['set_time_seconds']]
        })
        st.bar_chart(data=chart_data, x="Algorithmic Approach", y="Time Elapsed (Seconds)")
