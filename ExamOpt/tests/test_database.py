"""
Tests for Database Layer and Data Persistence
Covers requirements:
6. Duplicate registrations prevented
7. Invalid subject registrations rejected
18. Persistence of records after application restart / reconnection
Foreign key cascade delete verification
Sample dataset loader verification
"""

import gc
import os
import sqlite3
import tempfile
import time
import pytest
from database import db


@pytest.fixture
def temp_db():
    """Create a clean isolated temporary SQLite database for tests."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db.init_db(path)
    yield path
    gc.collect()
    for _ in range(5):
        try:
            if os.path.exists(path):
                os.remove(path)
            break
        except PermissionError:
            time.sleep(0.05)


def test_add_and_retrieve_students(temp_db):
    """Test adding students and searching them."""
    db.add_student("S001", "Alice Smith", db_path=temp_db)
    db.add_student("S002", "Bob Jones", db_path=temp_db)

    students = db.get_all_students(db_path=temp_db)
    assert len(students) == 2
    assert students[0]["student_id"] == "S001"
    assert students[1]["student_id"] == "S002"

    # Duplicate student ID check
    with pytest.raises(ValueError, match="already exists"):
        db.add_student("S001", "Duplicate Alice", db_path=temp_db)


def test_add_and_retrieve_subjects(temp_db):
    """Test adding and updating subjects."""
    db.add_subject("SUB01", "Linear Algebra", 3.0, db_path=temp_db)
    s = db.get_subject("SUB01", db_path=temp_db)
    assert s is not None
    assert s["subject_name"] == "Linear Algebra"
    assert s["duration"] == 3.0

    # Duplicate subject ID check
    with pytest.raises(ValueError, match="already exists"):
        db.add_subject("SUB01", "Duplicate Subject", db_path=temp_db)


def test_duplicate_and_invalid_registrations(temp_db):
    """
    Test 6 & 7:
    - Attempting to register non-existent student or subject raises ValueError.
    - Duplicate registration of same student to same subject is ignored/prevented.
    """
    db.add_student("S001", "Alice", db_path=temp_db)
    db.add_subject("SUB01", "Math", 3.0, db_path=temp_db)

    # Invalid subject
    with pytest.raises(ValueError, match="does not exist"):
        db.register_student_subjects("S001", ["NON_EXISTENT_SUB"], db_path=temp_db)

    # Invalid student
    with pytest.raises(ValueError, match="does not exist"):
        db.register_student_subjects("NON_EXISTENT_STUDENT", ["SUB01"], db_path=temp_db)

    # Valid registration
    count1 = db.register_student_subjects("S001", ["SUB01"], db_path=temp_db)
    assert count1 == 1

    # Duplicate registration (ignored safely without throwing unhandled exception)
    count2 = db.register_student_subjects("S001", ["SUB01"], db_path=temp_db)
    assert count2 == 0

    regs = db.get_registrations_for_student("S001", db_path=temp_db)
    assert len(regs) == 1


def test_cascade_delete_student_and_subject(temp_db):
    """Cascade delete test: deleting a student removes their registrations."""
    db.add_student("S001", "Alice", db_path=temp_db)
    db.add_subject("SUB01", "Math", 3.0, db_path=temp_db)
    db.register_student_subjects("S001", ["SUB01"], db_path=temp_db)

    assert len(db.get_all_registrations(db_path=temp_db)) == 1

    # Delete student
    db.delete_student("S001", db_path=temp_db)
    assert len(db.get_all_registrations(db_path=temp_db)) == 0


def test_persistence_across_connections(temp_db):
    """
    Test 18: Records written to SQLite persist across distinct connections / sessions.
    """
    db.add_student("S999", "Persistent Student", db_path=temp_db)
    db.add_subject("SUB999", "Persistent Subject", 2.5, db_path=temp_db)

    # Open completely new independent connection
    conn2 = sqlite3.connect(temp_db)
    cursor = conn2.cursor()
    cursor.execute("SELECT student_name FROM students WHERE student_id = 'S999';")
    row = cursor.fetchone()
    conn2.close()

    assert row is not None
    assert row[0] == "Persistent Student"


def test_sample_dataset_loader(temp_db):
    """Verify sample dataset loader populates >=20 students and >=8 subjects."""
    res = db.load_sample_dataset(db_path=temp_db)
    assert res["students"] >= 20
    assert res["subjects"] >= 8
    assert res["registrations"] >= 20

    counts = db.get_dashboard_counts(db_path=temp_db)
    assert counts["total_students"] >= 20
    assert counts["total_subjects"] >= 8
    assert counts["total_registrations"] >= 20
