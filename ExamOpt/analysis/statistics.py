"""
ExamOpt Statistical Analysis Module
Computes rigorous mathematical metrics for institutional and student workloads:
- Mean: mean = sum(x) / n
- Population Variance: variance = sum((x - mean)^2) / n
- Population Standard Deviation: std_dev = sqrt(variance)
Supports both production calendars and experimental graph-colouring schedules.
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Dict, List, Optional
import numpy as np


def compute_population_statistics(values: List[float | int]) -> Dict[str, float]:
    """
    Compute population mean, population variance, and population standard deviation.
    Uses population formulas (n in denominator, ddof=0):
    mean = sum(x) / n
    variance = sum((x - mean)^2) / n
    std_dev = sqrt(variance)
    """
    if not values:
        return {"count": 0, "mean": 0.0, "variance": 0.0, "std_dev": 0.0}

    n = len(values)
    mean_val = float(sum(values)) / float(n)
    variance_val = float(sum((x - mean_val) ** 2 for x in values)) / float(n)
    std_dev_val = math.sqrt(variance_val)

    return {
        "count": n,
        "mean": round(mean_val, 4),
        "variance": round(variance_val, 4),
        "std_dev": round(std_dev_val, 4),
    }


def analyze_institutional_workload(
    timetable_entries: List[Dict[str, Any]],
    schedule_type: str = "experimental",
) -> Dict[str, Any]:
    """
    Calculate institutional workload: distribution of examinations per day/slot.
    
    For production schedules (1 exam per day college-wide):
    - Each day has exactly 1 exam.
    - Institutional variance across exam days is mathematically 0.0.
    
    For experimental schedules (graph-colouring slots):
    - Each slot/day can hold multiple non-conflicting exams.
    - Computes population mean, variance, and standard deviation.
    """
    if not timetable_entries:
        return {
            "schedule_type": schedule_type,
            "total_days": 0,
            "total_exams": 0,
            "daily_exam_counts": {},
            "mean": 0.0,
            "variance": 0.0,
            "std_dev": 0.0,
            "explanation": "No timetable entries to analyze.",
        }

    # Group examinations by date/slot
    date_key = "examination_date" if "examination_date" in timetable_entries[0] else "slot_number"
    day_counts: Dict[str, int] = defaultdict(int)
    for entry in timetable_entries:
        day = str(entry.get(date_key, entry.get("slot_number", "Day 1")))
        day_counts[day] += 1

    counts_list = list(day_counts.values())
    stats = compute_population_statistics(counts_list)

    if schedule_type == "production":
        explanation = (
            "Under the strict production constraint of exactly ONE examination per day "
            "across the entire college, every scheduled examination day hosts exactly 1 exam. "
            "Consequently, institutional workload variance across exam days is identically 0.0."
        )
    else:
        explanation = (
            f"Experimental graph-colouring schedule distributed {len(timetable_entries)} examinations "
            f"across {len(day_counts)} distinct days/slots. Institutional variance measures "
            f"the uniformity of examination density across days."
        )

    return {
        "schedule_type": schedule_type,
        "total_days": len(day_counts),
        "total_exams": len(timetable_entries),
        "daily_exam_counts": dict(sorted(day_counts.items())),
        "mean": stats["mean"],
        "variance": stats["variance"],
        "std_dev": stats["std_dev"],
        "explanation": explanation,
    }


def analyze_student_workloads(
    timetable_entries: List[Dict[str, Any]],
    registrations: List[Dict[str, Any]],
    total_schedule_days: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Calculate individual and aggregate student workloads.
    
    For each student:
    - Total registered examinations.
    - Daily workload distribution vector over all schedule days.
    - Mean daily workload = total_exams / total_days.
    - Population variance and standard deviation across all schedule days.
    - Maximum examinations on a single day.
    - Consecutive examination days count.
    
    Also computes aggregate cohort statistics (cohort average variance and SD).
    """
    if not timetable_entries or not registrations:
        return {
            "student_metrics": [],
            "cohort_avg_variance": 0.0,
            "cohort_avg_std_dev": 0.0,
            "max_daily_workload": 0,
            "students_with_consecutive_exams": 0,
        }

    # Map subject_id -> examination day index (0, 1, ..., D-1)
    # Distinct dates in chronological order
    date_key = "examination_date" if "examination_date" in timetable_entries[0] else "slot_number"
    ordered_days = sorted(list({str(e.get(date_key, e.get("slot_number"))) for e in timetable_entries}))
    day_to_idx = {day: idx for idx, day in enumerate(ordered_days)}
    num_days = total_schedule_days or len(ordered_days)

    subject_to_day_idx: Dict[str, int] = {}
    for e in timetable_entries:
        s_id = str(e["subject_id"])
        day = str(e.get(date_key, e.get("slot_number")))
        if day in day_to_idx:
            subject_to_day_idx[s_id] = day_to_idx[day]

    # Group registrations by student
    student_subjects: Dict[str, List[str]] = defaultdict(list)
    student_names: Dict[str, str] = {}
    for reg in registrations:
        s_id = str(reg["student_id"]).strip()
        sub_id = str(reg["subject_id"]).strip()
        student_subjects[s_id].append(sub_id)
        if "student_name" in reg:
            student_names[s_id] = reg["student_name"]

    student_metrics: List[Dict[str, Any]] = []
    consecutive_students_count = 0

    for s_id, subs in sorted(student_subjects.items()):
        # Daily workload vector for this student across all num_days
        daily_vector = [0] * num_days
        for sub in subs:
            if sub in subject_to_day_idx:
                d_idx = subject_to_day_idx[sub]
                if 0 <= d_idx < num_days:
                    daily_vector[d_idx] += 1

        stats = compute_population_statistics(daily_vector)
        max_daily = max(daily_vector) if daily_vector else 0

        # Detect consecutive exam days
        consecutive_pairs = 0
        for i in range(len(daily_vector) - 1):
            if daily_vector[i] > 0 and daily_vector[i + 1] > 0:
                consecutive_pairs += 1

        if consecutive_pairs > 0:
            consecutive_students_count += 1

        student_metrics.append({
            "student_id": s_id,
            "student_name": student_names.get(s_id, s_id),
            "total_exams": len(subs),
            "mean_daily_workload": stats["mean"],
            "workload_variance": stats["variance"],
            "workload_std_dev": stats["std_dev"],
            "max_exams_per_day": max_daily,
            "consecutive_exam_days": consecutive_pairs,
            "daily_distribution": daily_vector,
        })

    # Cohort averages
    if student_metrics:
        avg_var = float(np.mean([m["workload_variance"] for m in student_metrics]))
        avg_sd = float(np.mean([m["workload_std_dev"] for m in student_metrics]))
        cohort_max = max(m["max_exams_per_day"] for m in student_metrics)
    else:
        avg_var = 0.0
        avg_sd = 0.0
        cohort_max = 0

    return {
        "student_metrics": student_metrics,
        "cohort_avg_variance": round(avg_var, 4),
        "cohort_avg_std_dev": round(avg_sd, 4),
        "max_daily_workload": cohort_max,
        "students_with_consecutive_exams": consecutive_students_count,
        "total_evaluated_students": len(student_metrics),
    }

