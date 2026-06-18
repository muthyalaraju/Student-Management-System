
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