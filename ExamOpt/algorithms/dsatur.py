"""
ExamOpt DSATUR (Degree of Saturation) Graph Colouring Algorithm
Implements Brélaz's DSATUR heuristic for graph colouring.
"""

from __future__ import annotations

import time
from typing import Dict, List, Set
from algorithms.graph_builder import ConflictGraph
from algorithms.greedy import ColouringResult, validate_colouring


def dsatur_colouring(graph: ConflictGraph) -> ColouringResult:
    """
    DSATUR Algorithm:
    1. Initially mark every vertex uncoloured.
    2. Calculate saturation degree for each uncoloured vertex
       (number of distinct colours used by coloured neighbours).
    3. Select the uncoloured vertex with the highest saturation degree.
    4. Break ties using highest vertex degree.
    5. Break remaining ties deterministically using subject ID.
    6. Assign the smallest available colour (0, 1, 2, ...).
    7. Update neighbouring saturation degrees.
    8. Repeat until every vertex is coloured.
    """
    start_time = time.perf_counter()

    mapping: Dict[str, int] = {}
    uncoloured: Set[str] = set(graph.vertices)

    # Track distinct colours used by neighbours of each vertex
    # vertex -> set of distinct colors of its neighbors
    neighbor_colors: Dict[str, Set[int]] = {v: set() for v in graph.vertices}
    degrees: Dict[str, int] = graph.degrees

    while uncoloured:
        # Step 3, 4, 5: Find vertex with max saturation degree, tie-break by max degree, then subject_id
        # Key: (-len(neighbor_colors[v]), -degrees[v], v)
        best_vertex = min(
            uncoloured,
            key=lambda v: (-len(neighbor_colors[v]), -degrees[v], v),
        )

        # Step 6: Assign smallest available colour not in best_vertex's neighbor_colors
        used = neighbor_colors[best_vertex]
        assigned_color = 0
        while assigned_color in used:
            assigned_color += 1

        mapping[best_vertex] = assigned_color
        uncoloured.remove(best_vertex)

        # Step 7: Update neighbouring saturation sets
        for neighbor in graph.neighbors(best_vertex):
            if neighbor in uncoloured:
                neighbor_colors[neighbor].add(assigned_color)

    elapsed = time.perf_counter() - start_time
    num_colors = max(mapping.values()) + 1 if mapping else 0

    # Validate output
    is_valid = validate_colouring(graph, mapping)

    return ColouringResult(
        algorithm_name="DSATUR",
        mapping=mapping,
        num_colors=num_colors,
        execution_time=elapsed,
        is_valid=is_valid,
    )

