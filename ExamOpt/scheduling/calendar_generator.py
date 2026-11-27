"""
ExamOpt Calendar Generator Module
Provides modular calendar date calculation for examination timetables.
"""

from __future__ import annotations

import datetime
from typing import List, Optional, Set


def generate_dates(
    start_date: datetime.date,
    count: int,
    exclude_weekends: bool = False,
    holidays: Optional[Set[datetime.date]] = None,
) -> List[datetime.date]:
    """
    Generate 'count' valid examination dates starting from start_date.
    
    Parameters:
    - start_date: First permissible examination date.
    - count: Number of examination dates required (must be >= 0).
    - exclude_weekends: If True, skips Saturday (weekday 5) and Sunday (weekday 6).
    - holidays: Optional set of specific dates to exclude.
    
    Returns:
    - Ordered list of datetime.date objects.
    """
    if count < 0:
        raise ValueError(f"Date count must be non-negative, got {count}.")
    if count == 0:
        return []

    holidays_set = holidays or set()
    dates: List[datetime.date] = []
    current_date = start_date

    while len(dates) < count:
        is_weekend = exclude_weekends and (current_date.weekday() >= 5)
        is_holiday = current_date in holidays_set

        if not is_weekend and not is_holiday:
            dates.append(current_date)

        current_date += datetime.timedelta(days=1)

    return dates

