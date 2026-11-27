"""
Tests for Scheduling and Calendar Modules
Covers requirements:
15. Correct actual date assignment
16. Every production timetable subject appearing exactly once
17. No duplicate production examination dates
Modular calendar generator (weekend inclusion/exclusion)
CSV export format and content
"""

import datetime
import pytest
from scheduling.calendar_generator import generate_dates
from scheduling.timetable import (
    generate_production_timetable,
    generate_experimental_timetable,
    export_timetable_to_csv,
)
from algorithms.greedy import ColouringResult


def test_calendar_generator_consecutive_days():
    """Verify consecutive date generation including weekends."""
    start = datetime.date(2026, 12, 1)  # Tuesday
    dates = generate_dates(start, 5, exclude_weekends=False)
    expected = [
        datetime.date(2026, 12, 1),
        datetime.date(2026, 12, 2),
        datetime.date(2026, 12, 3),
        datetime.date(2026, 12, 4),
        datetime.date(2026, 12, 5),  # Saturday
    ]
    assert dates == expected


def test_calendar_generator_excluding_weekends():
    """Verify modular weekend skipping functionality."""
    start = datetime.date(2026, 12, 4)  # Friday
    dates = generate_dates(start, 3, exclude_weekends=True)
    expected = [
        datetime.date(2026, 12, 4),  # Friday
        datetime.date(2026, 12, 7),  # Monday (skips Dec 5 Sat, Dec 6 Sun)
        datetime.date(2026, 12, 8),  # Tuesday
    ]
    assert dates == expected


def test_production_timetable_every_subject_once_and_no_duplicate_dates():
    """
    Test 15, 16, 17:
    - Production timetable strictly assigns ONE examination per day.
    - Every subject appears exactly once.
    - No two examinations on the same date.
    - No examination scheduled before start date.
    """
    subjects = [
        {"subject_id": "SUB101", "subject_name": "Math", "duration": 3.0},
        {"subject_id": "SUB102", "subject_name": "Data Structures", "duration": 3.0},
        {"subject_id": "SUB103", "subject_name": "DBMS", "duration": 3.0},
        {"subject_id": "SUB104", "subject_name": "Python", "duration": 3.0},
    ]
    start_date = datetime.date(2026, 12, 1)

    timetable = generate_production_timetable(subjects, start_date, ordering_algorithm="DSATUR")

    assert len(timetable) == 4

    scheduled_subjects = [entry["subject_id"] for entry in timetable]
    assert sorted(scheduled_subjects) == ["SUB101", "SUB102", "SUB103", "SUB104"]

    scheduled_dates = [entry["examination_date"] for entry in timetable]
    # Unique dates
    assert len(scheduled_dates) == len(set(scheduled_dates))

    # All dates >= start_date
    for d_str in scheduled_dates:
        d_obj = datetime.datetime.strptime(d_str, "%Y-%m-%d").date()
        assert d_obj >= start_date


def test_timetable_csv_export():
    """Verify CSV export contains header and correct rows."""
    timetable = [
        {
            "day_number": 1,
            "subject_id": "SUB101",
            "subject_name": "Math",
            "examination_date": "2026-12-01",
            "algorithm": "Welsh–Powell",
            "schedule_type": "production",
        }
    ]
    csv_str = export_timetable_to_csv(timetable)
    assert "day_number,subject_id,subject_name,examination_date,algorithm,schedule_type" in csv_str
    assert "SUB101" in csv_str
    assert "2026-12-01" in csv_str

