"""
Tests for Statistical Analysis Module
Covers requirements:
14. Correct statistical calculations (mean, population variance, standard deviation)
Institutional workload calculations for production and experimental schedules
Individual student workload metrics and consecutive exam days detection
"""

import math
import numpy as np
import pytest
from analysis.statistics import (
    compute_population_statistics,
    analyze_institutional_workload,
    analyze_student_workloads,
)


def test_population_statistics_manual_verification():
    """
    Test 14: Population statistics calculation against manual ground truth.
    Dataset: [2, 4, 4, 4, 5, 5, 7, 9]
    n = 8
    sum = 40 => mean = 5.0
    sum((x - mean)^2) = 9 + 1 + 1 + 1 + 0 + 0 + 4 + 16 = 32
    variance = 32 / 8 = 4.0
    std_dev = sqrt(4.0) = 2.0
    """
    data = [2, 4, 4, 4, 5, 5, 7, 9]
    res = compute_population_statistics(data)

    assert res["count"] == 8
    assert res["mean"] == 5.0
    assert res["variance"] == 4.0
    assert res["std_dev"] == 2.0

    # Cross check with NumPy ddof=0
    assert math.isclose(res["mean"], float(np.mean(data)))
    assert math.isclose(res["variance"], float(np.var(data, ddof=0)))
    assert math.isclose(res["std_dev"], float(np.std(data, ddof=0)))


def test_empty_statistics():
    """Empty dataset returns zeroes safely."""
    res = compute_population_statistics([])
    assert res["count"] == 0
    assert res["mean"] == 0.0
    assert res["variance"] == 0.0
    assert res["std_dev"] == 0.0


def test_production_institutional_workload_zero_variance():
    """
    Under the production constraint (1 examination per day college-wide),
    each day has count = 1. Variance must be 0.0.
    """
    entries = [
        {"subject_id": "SUB1", "examination_date": "2026-12-01"},
        {"subject_id": "SUB2", "examination_date": "2026-12-02"},
        {"subject_id": "SUB3", "examination_date": "2026-12-03"},
        {"subject_id": "SUB4", "examination_date": "2026-12-04"},
    ]
    res = analyze_institutional_workload(entries, schedule_type="production")

    assert res["total_days"] == 4
    assert res["total_exams"] == 4
    assert res["mean"] == 1.0
    assert res["variance"] == 0.0
    assert res["std_dev"] == 0.0
    assert "identically 0.0" in res["explanation"]


def test_experimental_institutional_workload():
    """Experimental schedule with slots holding multiple exams."""
    entries = [
        {"subject_id": "SUB1", "slot_number": 1},
        {"subject_id": "SUB2", "slot_number": 1},
        {"subject_id": "SUB3", "slot_number": 2},
        {"subject_id": "SUB4", "slot_number": 2},
    ]
    res = analyze_institutional_workload(entries, schedule_type="experimental")
    # Slot 1 has 2, Slot 2 has 2 => mean = 2, var = 0
    assert res["total_days"] == 2
    assert res["mean"] == 2.0
    assert res["variance"] == 0.0


def test_student_workload_consecutive_days_detection():
    """
    Student S1 has exams on Day 1 (2026-12-01) and Day 2 (2026-12-02) => consecutive.
    Student S2 has exam only on Day 1 => not consecutive.
    """
    timetable = [
        {"subject_id": "SUB1", "examination_date": "2026-12-01"},
        {"subject_id": "SUB2", "examination_date": "2026-12-02"},
        {"subject_id": "SUB3", "examination_date": "2026-12-04"},
    ]
    registrations = [
        {"student_id": "S1", "subject_id": "SUB1", "student_name": "Alice"},
        {"student_id": "S1", "subject_id": "SUB2", "student_name": "Alice"},
        {"student_id": "S2", "subject_id": "SUB1", "student_name": "Bob"},
    ]

    analysis = analyze_student_workloads(timetable, registrations)
    assert analysis["total_evaluated_students"] == 2
    assert analysis["students_with_consecutive_exams"] == 1

    s1_metric = next(m for m in analysis["student_metrics"] if m["student_id"] == "S1")
    assert s1_metric["total_exams"] == 2
    assert s1_metric["consecutive_exam_days"] == 1

    s2_metric = next(m for m in analysis["student_metrics"] if m["student_id"] == "S2")
    assert s2_metric["total_exams"] == 1
    assert s2_metric["consecutive_exam_days"] == 0

