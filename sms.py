import sqlite3
import random
import time
import pandas as pd
import streamlit as st
import heapq

# Configuration
DB_NAME = "student_management.db"

# =========================================================================
# CORE MODULE 1: INDIVIDUAL REGISTRY VALIDATION (Original List vs Set Logic)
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
    
    start_time = time.perf_counter()
    _, dup_list = check_duplicates_with_list(existing_list, incoming_data)
    list_elapsed_time = time.perf_counter() - start_time
    
    start_time = time.perf_counter()
    unique_set, dup_set = check_duplicates_with_set(existing_set, incoming_data)
    set_elapsed_time = time.perf_counter() - start_time
    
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
# MODULE 2: GRAPH WORKFLOWS (BFS & A* ONLY - DFS & IDA* COMPLETELY REMOVED)
# =========================================================================

def generate_academic_prereq_graph(num_courses):
    """Generates an in-memory sequential course dependency curriculum tree structure."""
    random.seed(42) # Locked seed ensures stable tree generation for visual mapping
    adj_list = {i: [] for i in range(num_courses)}
    for i in range(num_courses):
        num_prereqs = random.randint(1, min(2, max(1, i))) if i > 0 else 0
        if num_prereqs > 0:
            chosen_prereqs = random.sample(range(i), k=num_prereqs)
            for p in chosen_prereqs:
                adj_list[p].append(i)
    return adj_list


def run_bfs_semester_grouping(graph, start):
    """
    Applies BREADTH-FIRST SEARCH (BFS) to perform level-order clustering.
    Groups classes logically into consecutive academic semesters.
    """
    visited = set([start])
    queue = [(start, 1)] # Structure tracking: (course_node, semester_level)
    semester_map = {}
    
    while queue:
        node, level = queue.pop(0)
        if level not in semester_map:
            semester_map[level] = []
        semester_map[level].append(node)
        
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, level + 1))
                
    return semester_map


def heuristic(current, target):
    """Estimates remaining distance values to target using linear indexing."""
    return abs(target - current)


def run_a_star_pathfinder(graph, start, target):
    """Applies INFORMED A* SEARCH to track the single fastest graduation pipeline."""
    pq = []
    heapq.heappush(pq, (heuristic(start, target), 0, start, [start]))
    visited = set()
    
    while pq:
        f_score, g_score, node, path = heapq.heappop(pq)
        if node in visited:
            continue
        if node == target:
            return path
        visited.add(node)
        
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                next_g = g_score + 1
                next_f = next_g + heuristic(neighbor, target)
                heapq.heappush(pq, (next_f, next_g, neighbor, path + [neighbor]))
    return None


def generate_ascii_path_graph(semester_map, optimal_path, max_display_levels=6):
    """
    Generates a high-fidelity visual topology map highlighting the specific 
    path generated during the graph process traversal.
    """
    path_set = set(optimal_path) if optimal_path else set()
    
    output = "✨ LIVE TOPOLOGY GRAPH: DISCOVERED GRADUATION PATHWAY ✨\n"
    output += "==============================================================\n"
    output += " Legend: [🟢 Course X] = Path Component  |  (Course X) = Alternative Node\n"
    output += "==============================================================\n\n"
    
    for level in sorted(semester_map.keys()):
        if level > max_display_levels:
            output += "       │\n       ▼\n[... Future Specialized Semesters Managed Successfully ...]\n"
            break
            
        courses = semester_map[level]
        nodes_styled = []
        
        # Format the nodes within this level layer
        for c in courses[:4]:
            if c in path_set:
                nodes_styled.append(f"🟢 [Course {c}]")
            else:
                nodes_styled.append(f"(Course {c})")
                
        if len(courses) > 4:
            nodes_styled.append(f"+{len(courses)-4} alternative modules")
            
        layer_str = "  |  ".join(nodes_styled)
        output += f" [Semester {level}] ──▶   {layer_str}\n"
        
        if level < max_display_levels and (level + 1) in semester_map:
            output += "                     │\n                     ▼\n"
            
    return output

# =========================================================================
# FRONTEND INTERFACE DASHBOARD (Streamlit Implementation Portal)
# =========================================================================

init_database()
st.set_page_config(page_title="Time Complexity Analyser", layout="wide")

tab1, tab2 = st.tabs(["⚡ Registry Ingestion (List vs Set)", "🕸️ Curriculum Planning (BFS & A* Search)"])

with tab1:
    st.title("🎓 Student Management System: Time Complexity Analyzer")
    st.markdown("This module benchmarks the lookup validation latency between linear arrays and structural hashing mappings.")
    
    st.sidebar.header("🛠️ Master Configuration Hub")
    st.sidebar.markdown("### **Tab 1 Options:**")
    initial_db_size = st.sidebar.slider("Existing Student database scale:", 1000, 100000, 20000, step=5000)

    if st.sidebar.button("Re-Seed & Initialize DB"):
        with st.spinner("Seeding database values..."):
            seed_database(initial_db_size)
        st.sidebar.success(f"Database setup complete with {initial_db_size} students!")

    batch_input_size = st.sidebar.number_input("New incoming Student ID submission quantity:", min_value=100, max_value=20000, value=5000, step=500)
    duplicate_rate = st.sidebar.slider("Intentional structural duplicate percentage (%):", 0, 100, 40)

    try:
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM students")
        current_db_total = cur.fetchone()[0]
        conn.close()
    except:
        current_db_total = 0

    st.sidebar.metric(label="Current DB Registry Records Status", value=f"{current_db_total:,} rows")

    if st.button("🚀 Run Enrollment Duplication Check Performance Benchmark"):
        if current_db_total == 0:
            seed_database(initial_db_size)
            current_db_total = initial_db_size

        with st.spinner("Processing execution matrices..."):
            results = run_enrollment_experiment(batch_input_size, duplicate_rate)
            
        st.header("📊 Operational Ingestion Metrics")
        col1, col2, col3 = st.columns(3)
        col1.metric(label="Scanned Submissions Total", value=f"{results['total_processed']:,}")
        col2.metric(label="Duplicates Blocked (Rejected)", value=f"{results['duplicates_rejected']:,}")
        col3.metric(label="Unique Ingestions Saved to SQLite DB", value=f"{results['new_enrolled']:,}")
            
        st.header("⏱️ Algorithmic Execution Time Comparison")
        col_left, col_right = st.columns([1, 1])
        with col_left:
            st.subheader("Performance Summary Data Matrix")
            st.write(f"**Python List Linear Search ($O(n)$):** `{results['list_time_seconds']:.6f}` seconds")
            st.write(f"**Python Set Hashing Lookup ($O(1)$):** `{results['set_time_seconds']:.6f}` seconds")
            st.info(f"💡 **Analysis Verdict:** Hashed Sets executed approximately **{results['speedup_factor']:.2f}x faster** than linear arrays at this database configuration capacity scale.")
        with col_right:
            chart_data = pd.DataFrame({
                "Algorithmic Approach": ["List Ingest O(n)", "Set Ingest O(1)"],
                "Time Elapsed (Seconds)": [results['list_time_seconds'], results['set_time_seconds']]
            })
            st.bar_chart(data=chart_data, x="Algorithmic Approach", y="Time Elapsed (Seconds)")

with tab2:
    st.title("System Architecture: Curriculum Prerequisite & Degree Planning")
    st.caption("Functional Scope: This implementation maps prerequisite paths. In this model, individual courses are mapped as Nodes, and requirements represent Directed Edges.")
    
    st.markdown("### 📚 Integrated Academic Processing Architecture")
    info_left, info_right = st.columns(2)
    with info_left:
        st.info("""
        **🔍 Uninformed Feature: Semester Grouping via BFS**
        The engine applies **Breadth-First Search (BFS)** to execute a level-order traversal of the curriculum framework. This process structures independent prerequisite tracks into discrete, chronological semester terms.
        """)
    with info_right:
        st.success("""
        **🎯 Informed Feature: Degree Track Optimization via A\***
        The engine applies **A\* Search** to map out the single most direct, optimal course progression sequence required to graduate with a specific specialized target degree option.
        """)
        
    st.markdown("---")
    st.sidebar.markdown("---")
    st.sidebar.markdown("### **Tab 2 Options:**")
    graph_scale = st.sidebar.slider("Academic Catalog Complexity Scale (Total Courses):", 50, 500, 100, step=50)
    
    st.markdown("### 🗺️ Custom Pathfinding Configurations")
    g_col1, g_col2 = st.columns(2)
    start_course = g_col1.number_input("Core Entrance Course ID:", min_value=0, max_value=graph_scale-1, value=0)
    target_course = g_col2.number_input("Target Specialization Graduation ID:", min_value=0, max_value=graph_scale-1, value=graph_scale-1)
    
    if st.button("⚡ Process Academic Map Operations"):
        with st.spinner("Compiling academic tree network parameters..."):
            academic_map = generate_academic_prereq_graph(graph_scale)
            
            # 1. Run BFS Logic to group levels
            semester_matrix = run_bfs_semester_grouping(academic_map, start_course)
            
            # 2. Run A* Pathfinder Logic
            optimal_route = run_a_star_pathfinder(academic_map, start_course, target_course)
            
        # Display Outputs Layout
        st.header("📉 Real-Time Plan Topology Diagnostic Output")
        
        out_left, out_right = st.columns([1.0, 1.0])
        
        with out_left:
            st.markdown("#### 🎓 Optimized Sequence Route (Calculated via A\*)")
            if optimal_route:
                st.code(" ──▶ ".join([f"Course {x}" for x in optimal_route]))
                st.caption(f"📌 **Path Length:** {len(optimal_route)} total milestones required from enrollment to completion.")
            else:
                st.error("⚠️ No continuous dependency link connects those specific module coordinates.")
                
            st.markdown("#### 📅 Semester Progression Blueprint (Categorized via BFS)")
            st.write(f"Total structured semester terms generated: **{len(semester_matrix)} semesters**")
            
            # Print tabular overview
            table_records = []
            for sem_id, courses_list in semester_matrix.items():
                table_records.append({
                    "Semester Index": f"Semester {sem_id}",
                    "Available Course Inventory Count": len(courses_list),
                    "Sample Eligible Classes": str(courses_list[:5]) + ("..." if len(courses_list)>5 else "")
                })
            st.table(pd.DataFrame(table_records))

        with out_right:
            st.markdown("#### 📊 Path Visualizer Image Matrix")
            # Render the custom topological graph map tracking the discovered path
            visual_graph_ascii = generate_ascii_path_graph(semester_matrix, optimal_route, max_display_levels=6)
            st.code(visual_graph_ascii, language="text")
