"""
ExamOpt Database Access Layer
Provides SQLite database connection management, schema initialization,
and parameterized CRUD operations for students, subjects, registrations,
and timetables with foreign key enforcement.
"""

from __future__ import annotations

import contextlib
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional, Tuple

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "examopt.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Establish and return a connection to the SQLite database with foreign keys enabled.
    """
    path = db_path or DEFAULT_DB_PATH
    Path(os.path.dirname(os.path.abspath(path))).mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextlib.contextmanager
def db_session(db_path: Optional[str] = None) -> Generator[sqlite3.Connection, None, None]:
    """
    Context manager providing a database connection that is guaranteed to commit and close.
    """
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[str] = None) -> None:
    """
    Initialize SQLite database tables using schema.sql.
    """
    with db_session(db_path) as conn:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            schema_script = f.read()
        conn.executescript(schema_script)


# ---------------------------------------------------------
# Student Operations
# ---------------------------------------------------------

def add_student(student_id: str, student_name: str, db_path: Optional[str] = None) -> bool:
    """
    Add a new student. Raises ValueError if student_id is empty or duplicate.
    """
    s_id = student_id.strip()
    s_name = student_name.strip()
    if not s_id or not s_name:
        raise ValueError("Student ID and Student Name cannot be empty.")

    try:
        with db_session(db_path) as conn:
            conn.execute(
                "INSERT INTO students (student_id, student_name) VALUES (?, ?);",
                (s_id, s_name),
            )
            return True
    except sqlite3.IntegrityError as e:
        raise ValueError(f"Student ID '{s_id}' already exists.") from e


def update_student(student_id: str, student_name: str, db_path: Optional[str] = None) -> bool:
    """
    Update a student's name.
    """
    s_id = student_id.strip()
    s_name = student_name.strip()
    if not s_id or not s_name:
        raise ValueError("Student ID and Student Name cannot be empty.")

    with db_session(db_path) as conn:
        cursor = conn.execute(
            "UPDATE students SET student_name = ? WHERE student_id = ?;",
            (s_name, s_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Student '{s_id}' not found.")
        return True


def delete_student(student_id: str, db_path: Optional[str] = None) -> bool:
    """
    Delete a student and their associated registrations (via CASCADE).
    """
    with db_session(db_path) as conn:
        cursor = conn.execute("DELETE FROM students WHERE student_id = ?;", (student_id.strip(),))
        if cursor.rowcount == 0:
            raise ValueError(f"Student '{student_id}' not found.")
        return True


def get_all_students(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Retrieve all students ordered by student_id.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute("SELECT student_id, student_name FROM students ORDER BY student_id ASC;")
        return [dict(row) for row in cursor.fetchall()]


def get_student(student_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Get a single student by ID.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            "SELECT student_id, student_name FROM students WHERE student_id = ?;",
            (student_id.strip(),),
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def search_students(query: str, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Search students by ID or name substring.
    """
    q = f"%{query.strip()}%"
    with db_session(db_path) as conn:
        cursor = conn.execute(
            "SELECT student_id, student_name FROM students WHERE student_id LIKE ? OR student_name LIKE ? ORDER BY student_id ASC;",
            (q, q),
        )
        return [dict(row) for row in cursor.fetchall()]


# ---------------------------------------------------------
# Subject Operations
# ---------------------------------------------------------

def add_subject(subject_id: str, subject_name: str, duration: float = 3.0, db_path: Optional[str] = None) -> bool:
    """
    Add a new examination subject.
    """
    sub_id = subject_id.strip()
    sub_name = subject_name.strip()
    if not sub_id or not sub_name:
        raise ValueError("Subject ID and Subject Name cannot be empty.")
    if duration <= 0:
        raise ValueError("Examination duration must be positive.")

    try:
        with db_session(db_path) as conn:
            conn.execute(
                "INSERT INTO subjects (subject_id, subject_name, duration) VALUES (?, ?, ?);",
                (sub_id, sub_name, float(duration)),
            )
            return True
    except sqlite3.IntegrityError as e:
        raise ValueError(f"Subject ID '{sub_id}' already exists.") from e


def update_subject(subject_id: str, subject_name: str, duration: float = 3.0, db_path: Optional[str] = None) -> bool:
    """
    Update subject name and duration.
    """
    sub_id = subject_id.strip()
    sub_name = subject_name.strip()
    if not sub_id or not sub_name:
        raise ValueError("Subject ID and Subject Name cannot be empty.")
    if duration <= 0:
        raise ValueError("Examination duration must be positive.")

    with db_session(db_path) as conn:
        cursor = conn.execute(
            "UPDATE subjects SET subject_name = ?, duration = ? WHERE subject_id = ?;",
            (sub_name, float(duration), sub_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Subject '{sub_id}' not found.")
        return True


def delete_subject(subject_id: str, db_path: Optional[str] = None) -> bool:
    """
    Delete a subject, its registrations, and its timetables (via CASCADE).
    """
    with db_session(db_path) as conn:
        cursor = conn.execute("DELETE FROM subjects WHERE subject_id = ?;", (subject_id.strip(),))
        if cursor.rowcount == 0:
            raise ValueError(f"Subject '{subject_id}' not found.")
        return True


def get_all_subjects(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Retrieve all examination subjects ordered by subject_id.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute("SELECT subject_id, subject_name, duration FROM subjects ORDER BY subject_id ASC;")
        return [dict(row) for row in cursor.fetchall()]


def get_subject(subject_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Get a single subject by ID.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            "SELECT subject_id, subject_name, duration FROM subjects WHERE subject_id = ?;",
            (subject_id.strip(),),
        )
        row = cursor.fetchone()
        return dict(row) if row else None


# ---------------------------------------------------------
# Registration Operations
# ---------------------------------------------------------

def register_student_subjects(student_id: str, subject_ids: List[str], db_path: Optional[str] = None) -> int:
    """
    Register a student for multiple subjects. Ignores duplicates if already registered.
    Validates that the student and all subjects exist.
    """
    s_id = student_id.strip()
    clean_subs = [s.strip() for s in subject_ids if s.strip()]

    with db_session(db_path) as conn:
        s_row = conn.execute("SELECT student_id FROM students WHERE student_id = ?;", (s_id,)).fetchone()
        if not s_row:
            raise ValueError(f"Student '{s_id}' does not exist.")

        for sub_id in clean_subs:
            sub_row = conn.execute("SELECT subject_id FROM subjects WHERE subject_id = ?;", (sub_id,)).fetchone()
            if not sub_row:
                raise ValueError(f"Subject '{sub_id}' does not exist.")

        inserted_count = 0
        for sub_id in clean_subs:
            try:
                conn.execute(
                    "INSERT INTO registrations (student_id, subject_id) VALUES (?, ?);",
                    (s_id, sub_id),
                )
                inserted_count += 1
            except sqlite3.IntegrityError:
                pass
        return inserted_count


def remove_registration(student_id: str, subject_id: str, db_path: Optional[str] = None) -> bool:
    """
    Remove a single registration.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM registrations WHERE student_id = ? AND subject_id = ?;",
            (student_id.strip(), subject_id.strip()),
        )
        return cursor.rowcount > 0


def delete_all_registrations_for_student(student_id: str, db_path: Optional[str] = None) -> int:
    """
    Remove all registrations for a student.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM registrations WHERE student_id = ?;",
            (student_id.strip(),),
        )
        return cursor.rowcount


def get_registrations_for_student(student_id: str, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get all subjects registered for a specific student.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT r.registration_id, r.student_id, r.subject_id, s.subject_name, s.duration
            FROM registrations r
            JOIN subjects s ON r.subject_id = s.subject_id
            WHERE r.student_id = ?
            ORDER BY r.subject_id ASC;
            """,
            (student_id.strip(),),
        )
        return [dict(row) for row in cursor.fetchall()]


def get_students_for_subject(subject_id: str, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get all students registered for a specific subject.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT r.registration_id, r.student_id, r.subject_id, st.student_name
            FROM registrations r
            JOIN students st ON r.student_id = st.student_id
            WHERE r.subject_id = ?
            ORDER BY r.student_id ASC;
            """,
            (subject_id.strip(),),
        )
        return [dict(row) for row in cursor.fetchall()]


def get_all_registrations(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get all registrations with student and subject details.
    """
    with db_session(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT r.registration_id, r.student_id, st.student_name, r.subject_id, s.subject_name
            FROM registrations r
            JOIN students st ON r.student_id = st.student_id
            JOIN subjects s ON r.subject_id = s.subject_id
            ORDER BY r.student_id ASC, r.subject_id ASC;
            """
        )
        return [dict(row) for row in cursor.fetchall()]


# ---------------------------------------------------------
# Timetable Operations
# ---------------------------------------------------------

def save_timetable(
    entries: List[Dict[str, Any]],
    algorithm: str,
    schedule_type: str = "production",
    db_path: Optional[str] = None,
) -> int:
    """
    Save generated timetable entries to the database.
    Each entry must contain 'subject_id' and 'examination_date'.
    """
    with db_session(db_path) as conn:
        inserted = 0
        for entry in entries:
            conn.execute(
                """
                INSERT INTO timetables (subject_id, examination_date, algorithm, schedule_type)
                VALUES (?, ?, ?, ?);
                """,
                (
                    entry["subject_id"].strip(),
                    str(entry["examination_date"]).strip(),
                    algorithm,
                    schedule_type,
                ),
            )
            inserted += 1
        return inserted


def get_latest_timetable(
    schedule_type: str = "production",
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve the most recently saved timetable for a given schedule type.
    """
    with db_session(db_path) as conn:
        latest_row = conn.execute(
            """
            SELECT algorithm, MAX(timetable_id) as max_id
            FROM timetables
            WHERE schedule_type = ?
            GROUP BY algorithm
            ORDER BY max_id DESC
            LIMIT 1;
            """,
            (schedule_type,),
        ).fetchone()

        if not latest_row:
            return []

        latest_algo = latest_row["algorithm"]
        cursor = conn.execute(
            """
            SELECT t.timetable_id, t.subject_id, s.subject_name, s.duration,
                   t.examination_date, t.algorithm, t.schedule_type
            FROM timetables t
            JOIN subjects s ON t.subject_id = s.subject_id
            WHERE t.schedule_type = ? AND t.algorithm = ?
            ORDER BY t.examination_date ASC, t.subject_id ASC;
            """,
            (schedule_type, latest_algo),
        )
        return [dict(row) for row in cursor.fetchall()]


def clear_timetables(schedule_type: Optional[str] = None, db_path: Optional[str] = None) -> int:
    """
    Clear stored timetables, optionally filtered by schedule_type.
    """
    with db_session(db_path) as conn:
        if schedule_type:
            cursor = conn.execute("DELETE FROM timetables WHERE schedule_type = ?;", (schedule_type,))
        else:
            cursor = conn.execute("DELETE FROM timetables;")
        return cursor.rowcount


# ---------------------------------------------------------
# Dashboard & Summary Operations
# ---------------------------------------------------------

def get_dashboard_counts(db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Return summary statistics for the dashboard.
    """
    with db_session(db_path) as conn:
        total_students = conn.execute("SELECT COUNT(*) FROM students;").fetchone()[0]
        total_subjects = conn.execute("SELECT COUNT(*) FROM subjects;").fetchone()[0]
        total_registrations = conn.execute("SELECT COUNT(*) FROM registrations;").fetchone()[0]
        total_timetables = conn.execute("SELECT COUNT(DISTINCT examination_date) FROM timetables WHERE schedule_type = 'production';").fetchone()[0]
        latest_entry = conn.execute(
            "SELECT algorithm FROM timetables WHERE schedule_type = 'production' ORDER BY timetable_id DESC LIMIT 1;"
        ).fetchone()
        latest_algorithm = latest_entry[0] if latest_entry else "None"

    return {
        "total_students": total_students,
        "total_subjects": total_subjects,
        "total_registrations": total_registrations,
        "scheduled_days": total_timetables,
        "latest_algorithm": latest_algorithm,
    }


# ---------------------------------------------------------
# Sample Data Loader
# ---------------------------------------------------------

def load_sample_dataset(db_path: Optional[str] = None) -> Dict[str, int]:
    """
    Populate database with sample data:
    - 20 students
    - 8 examination subjects
    - Multiple registrations per student with conflicting & non-conflicting pairings
    Does not overwrite or delete existing records; uses INSERT OR IGNORE.
    """
    init_db(db_path)

    sample_subjects = [
        ("SUB101", "Discrete Mathematics & Graph Theory", 3.0),
        ("SUB102", "Data Structures & Algorithms", 3.0),
        ("SUB103", "Relational Database Management Systems", 3.0),
        ("SUB104", "Python Programming & Data Science", 3.0),
        ("SUB105", "Operating Systems & System Architecture", 3.0),
        ("SUB106", "Computer Networks & Security", 3.0),
        ("SUB107", "Software Engineering & Agile Methods", 3.0),
        ("SUB108", "Cloud Computing & DevOps", 3.0),
    ]

    sample_students = [
        ("STU001", "Aarav Sharma"),
        ("STU002", "Ananya Iyer"),
        ("STU003", "Rohan Verma"),
        ("STU004", "Priya Nair"),
        ("STU005", "Vikram Malhotra"),
        ("STU006", "Sneha Patel"),
        ("STU007", "Karthik Reddy"),
        ("STU008", "Ishita Sengupta"),
        ("STU009", "Arjun Das"),
        ("STU010", "Meera Joshi"),
        ("STU011", "Aditya Kulkarni"),
        ("STU012", "Divya Pillai"),
        ("STU013", "Siddharth Rao"),
        ("STU014", "Rhea Kapoor"),
        ("STU015", "Manish Chawla"),
        ("STU016", "Pooja Hegde"),
        ("STU017", "Gaurav Bhatt"),
        ("STU018", "Tanvi Deshmukh"),
        ("STU019", "Naveen Menon"),
        ("STU020", "Shreya Sen"),
    ]

    registrations_map = {
        "STU001": ["SUB101", "SUB102", "SUB104"],
        "STU002": ["SUB101", "SUB103", "SUB105"],
        "STU003": ["SUB102", "SUB103", "SUB104"],
        "STU004": ["SUB101", "SUB104", "SUB106"],
        "STU005": ["SUB102", "SUB105", "SUB106"],
        "STU006": ["SUB103", "SUB104", "SUB105"],
        "STU007": ["SUB101", "SUB102", "SUB103"],
        "STU008": ["SUB104", "SUB105", "SUB107"],
        "STU009": ["SUB102", "SUB106", "SUB107"],
        "STU010": ["SUB101", "SUB105"],
        "STU011": ["SUB103", "SUB106"],
        "STU012": ["SUB102", "SUB104", "SUB108"],
        "STU013": ["SUB101", "SUB106", "SUB108"],
        "STU014": ["SUB103", "SUB105"],
        "STU015": ["SUB104", "SUB106"],
        "STU016": ["SUB101", "SUB102"],
        "STU017": ["SUB105", "SUB107"],
        "STU018": ["SUB106", "SUB108"],
        "STU019": ["SUB102", "SUB107"],
        "STU020": ["SUB103", "SUB104"],
    }

    students_added = 0
    subjects_added = 0
    regs_added = 0

    with db_session(db_path) as conn:
        for sub_id, sub_name, dur in sample_subjects:
            cur = conn.execute(
                "INSERT OR IGNORE INTO subjects (subject_id, subject_name, duration) VALUES (?, ?, ?);",
                (sub_id, sub_name, dur),
            )
            students_added += cur.rowcount

        for s_id, s_name in sample_students:
            cur = conn.execute(
                "INSERT OR IGNORE INTO students (student_id, student_name) VALUES (?, ?);",
                (s_id, s_name),
            )
            subjects_added += cur.rowcount

        for s_id, sub_ids in registrations_map.items():
            for sub_id in sub_ids:
                cur = conn.execute(
                    "INSERT OR IGNORE INTO registrations (student_id, subject_id) VALUES (?, ?);",
                    (s_id, sub_id),
                )
                regs_added += cur.rowcount

    return {
        "students": len(sample_students),
        "subjects": len(sample_subjects),
        "registrations": sum(len(v) for v in registrations_map.values()),
    }
