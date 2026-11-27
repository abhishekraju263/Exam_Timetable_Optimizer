"""
ExamOpt Timetable Generation Module
Generates production schedules (strictly ONE examination per day college-wide)
and experimental graph-colouring period schedules, and provides CSV export.
"""

from __future__ import annotations

import csv
import datetime
import io
from typing import Any, Dict, List, Optional
from scheduling.calendar_generator import generate_dates
from algorithms.greedy import ColouringResult


def generate_production_timetable(
    subjects: List[Dict[str, Any]],
    start_date: datetime.date,
    ordering_algorithm: Optional[str] = "None",
    algorithm_result: Optional[ColouringResult] = None,
    exclude_weekends: bool = False,
) -> List[Dict[str, Any]]:
    """
    Generate production timetable subject to the strict constraint:
    ONLY ONE examination across the entire college per day.
    
    Every subject appears exactly once.
    No two examinations share a date.
    No examination is scheduled before start_date.
    
    If algorithm_result is provided, subjects can be sequenced according to colour
    classes or algorithm order; however, each subject is still placed on its own unique day.
    """
    if not subjects:
        return []

    # Build subject lookup
    sub_map = {str(s["subject_id"]): s for s in subjects}

    # Determine sequence of subjects
    ordered_subject_ids: List[str] = []
    if algorithm_result and algorithm_result.mapping:
        # Sort by colour index first, then subject_id
        ordered_subject_ids = sorted(
            [s_id for s_id in algorithm_result.mapping if s_id in sub_map],
            key=lambda sid: (algorithm_result.mapping[sid], sid),
        )
        # Append any subjects that were not part of the algorithm mapping
        for s_id in sorted(sub_map.keys()):
            if s_id not in ordered_subject_ids:
                ordered_subject_ids.append(s_id)
    else:
        ordered_subject_ids = sorted(sub_map.keys())

    # Generate distinct consecutive calendar dates
    exam_dates = generate_dates(start_date, len(ordered_subject_ids), exclude_weekends=exclude_weekends)

    timetable: List[Dict[str, Any]] = []
    assigned_dates = set()

    for i, s_id in enumerate(ordered_subject_ids):
        date_obj = exam_dates[i]
        sub = sub_map[s_id]

        # Invariant checks
        if date_obj < start_date:
            raise ValueError(f"Date {date_obj} is before start date {start_date}.")
        if date_obj in assigned_dates:
            raise ValueError(f"Duplicate date detected: {date_obj} already assigned.")

        assigned_dates.add(date_obj)

        timetable.append({
            "day_number": i + 1,
            "subject_id": s_id,
            "subject_name": sub.get("subject_name", s_id),
            "duration": sub.get("duration", 3.0),
            "examination_date": date_obj.strftime("%Y-%m-%d"),
            "algorithm": ordering_algorithm or "None",
            "schedule_type": "production",
        })

    return timetable


def generate_experimental_timetable(
    subjects: List[Dict[str, Any]],
    algorithm_result: ColouringResult,
    start_date: datetime.date,
    exclude_weekends: bool = False,
) -> List[Dict[str, Any]]:
    """
    Generate experimental timetable where each colour class is assigned to a distinct
    examination slot/day.
    
    Multiple non-conflicting subjects may be assigned to the same day/period.
    Total examination days = number of colours (chromatic number upper bound).
    """
    if not subjects or not algorithm_result.mapping:
        return []

    sub_map = {str(s["subject_id"]): s for s in subjects}
    num_slots = algorithm_result.num_colors

    # Generate dates for each colour slot
    slot_dates = generate_dates(start_date, num_slots, exclude_weekends=exclude_weekends)
    slot_date_map = {c: slot_dates[c].strftime("%Y-%m-%d") for c in range(num_slots)}

    timetable: List[Dict[str, Any]] = []

    for s_id, color in sorted(algorithm_result.mapping.items(), key=lambda x: (x[1], x[0])):
        sub = sub_map.get(s_id, {"subject_name": s_id, "duration": 3.0})
        timetable.append({
            "slot_number": color + 1,
            "color_class": color,
            "subject_id": s_id,
            "subject_name": sub.get("subject_name", s_id),
            "duration": sub.get("duration", 3.0),
            "examination_date": slot_date_map[color],
            "algorithm": algorithm_result.algorithm_name,
            "schedule_type": "experimental",
        })

    return timetable


def export_timetable_to_csv(timetable_entries: List[Dict[str, Any]]) -> str:
    """
    Export timetable entries to a well-formatted CSV string.
    """
    if not timetable_entries:
        return ""

    fieldnames = list(timetable_entries[0].keys())
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in timetable_entries:
        writer.writerow(row)
    return output.getvalue()

