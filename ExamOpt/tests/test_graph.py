"""
Tests for Conflict Graph Construction and Validation
Covers requirements:
1. Two subjects sharing one student
2. Multiple subjects sharing different students
3. Subjects with no conflicts
4. Isolated vertices
5. Empty graph
8. Graph symmetry
9. Correct edge count
Known graph invariants (Complete graphs, Cycles)
"""

import pytest
from algorithms.graph_builder import ConflictGraph, build_conflict_graph


def test_empty_graph():
    """Test 5: Empty graph construction and properties."""
    g = ConflictGraph()
    assert g.num_vertices == 0
    assert g.num_edges == 0
    assert g.vertices == []
    assert g.edges == []
    assert g.validate() is True


def test_isolated_vertices():
    """Test 4: Subjects with no registrations are isolated vertices."""
    subjects = [
        {"subject_id": "SUB1", "subject_name": "Math"},
        {"subject_id": "SUB2", "subject_name": "Physics"},
    ]
    registrations = []
    g = build_conflict_graph(subjects, registrations)

    assert g.num_vertices == 2
    assert g.num_edges == 0
    assert g.degree("SUB1") == 0
    assert g.degree("SUB2") == 0
    assert g.neighbors("SUB1") == set()
    assert g.validate() is True


def test_two_subjects_sharing_one_student():
    """Test 1: Two subjects sharing one student generates 1 edge."""
    subjects = [
        {"subject_id": "SUB1", "subject_name": "Math"},
        {"subject_id": "SUB2", "subject_name": "Physics"},
    ]
    registrations = [
        {"student_id": "S1", "subject_id": "SUB1"},
        {"student_id": "S1", "subject_id": "SUB2"},
    ]
    g = build_conflict_graph(subjects, registrations)

    assert g.num_vertices == 2
    assert g.num_edges == 1
    assert ("SUB1", "SUB2") in g.edges
    assert g.get_conflicting_students("SUB1", "SUB2") == ["S1"]
    assert g.validate() is True


def test_multiple_subjects_sharing_different_students():
    """
    Test 2 & 9: Multiple subjects sharing different students.
    Verifies user prompt specification example:
    S001: Mathematics, Statistics
    S002: Mathematics, Python
    S003: Statistics, Python
    S004: Mathematics, DBMS
    S005: Python, DBMS
    Expected: 4 vertices, 5 edges.
    """
    subjects = [
        {"subject_id": "DBMS", "subject_name": "Database"},
        {"subject_id": "Mathematics", "subject_name": "Math"},
        {"subject_id": "Python", "subject_name": "Python"},
        {"subject_id": "Statistics", "subject_name": "Stats"},
    ]
    registrations = [
        {"student_id": "S001", "subject_id": "Mathematics"},
        {"student_id": "S001", "subject_id": "Statistics"},
        {"student_id": "S002", "subject_id": "Mathematics"},
        {"student_id": "S002", "subject_id": "Python"},
        {"student_id": "S003", "subject_id": "Statistics"},
        {"student_id": "S003", "subject_id": "Python"},
        {"student_id": "S004", "subject_id": "Mathematics"},
        {"student_id": "S004", "subject_id": "DBMS"},
        {"student_id": "S005", "subject_id": "Python"},
        {"student_id": "S005", "subject_id": "DBMS"},
    ]
    g = build_conflict_graph(subjects, registrations)

    assert g.num_vertices == 4
    assert g.num_edges == 5

    # Check edges
    expected_edges = [
        ("DBMS", "Mathematics"),
        ("DBMS", "Python"),
        ("Mathematics", "Python"),
        ("Mathematics", "Statistics"),
        ("Python", "Statistics"),
    ]
    assert g.edges == expected_edges
    assert g.validate() is True


def test_subjects_with_no_conflicts():
    """Test 3: Multiple students registered for single distinct subjects without conflicts."""
    subjects = [
        {"subject_id": "SUB1"},
        {"subject_id": "SUB2"},
        {"subject_id": "SUB3"},
    ]
    registrations = [
        {"student_id": "S1", "subject_id": "SUB1"},
        {"student_id": "S2", "subject_id": "SUB2"},
        {"student_id": "S3", "subject_id": "SUB3"},
    ]
    g = build_conflict_graph(subjects, registrations)
    assert g.num_vertices == 3
    assert g.num_edges == 0
    for sid in ["SUB1", "SUB2", "SUB3"]:
        assert g.degree(sid) == 0


def test_graph_symmetry_and_no_self_loops():
    """Test 8: Graph symmetry and prevention of self-loops."""
    g = ConflictGraph(["A", "B", "C"])
    g.add_edge("A", "B", student_id="S1")
    g.add_edge("B", "C", student_id="S2")

    # Undirected symmetry
    assert "B" in g.neighbors("A")
    assert "A" in g.neighbors("B")
    assert "C" in g.neighbors("B")
    assert "B" in g.neighbors("C")
    assert g.validate() is True

    # Self-loop should be rejected
    with pytest.raises(ValueError):
        g.add_edge("A", "A")


def test_complete_graph_known_properties():
    """Test complete graph K_4 where all 4 subjects mutually conflict."""
    g = ConflictGraph(["V1", "V2", "V3", "V4"])
    # 4 vertices, 4 * 3 / 2 = 6 edges
    nodes = ["V1", "V2", "V3", "V4"]
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            g.add_edge(nodes[i], nodes[j], student_id=f"S_{i}_{j}")

    assert g.num_vertices == 4
    assert g.num_edges == 6
    for v in nodes:
        assert g.degree(v) == 3
    assert g.validate() is True

