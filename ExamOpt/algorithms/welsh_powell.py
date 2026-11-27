"""
ExamOpt Welsh–Powell Graph Colouring Algorithm
Implements the Welsh–Powell degree-ordered graph colouring algorithm.
"""

from __future__ import annotations

import time
from typing import Dict, List, Set
from algorithms.graph_builder import ConflictGraph
from algorithms.greedy import ColouringResult, validate_colouring


def welsh_powell_colouring(graph: ConflictGraph) -> ColouringResult:
    """
    Welsh–Powell Algorithm:
    1. Calculate the degree of each vertex.
    2. Sort vertices in descending order of degree.
    3. Break degree ties deterministically using subject ID.
    4. Assign the same colour to non-adjacent vertices whenever possible.
    5. Continue until all vertices are coloured.
    """
    start_time = time.perf_counter()

    # Step 1, 2 & 3: Sort vertices by descending degree; tie-break deterministically by subject_id
    sorted_vertices = sorted(
        graph.vertices,
        key=lambda v: (-graph.degree(v), v),
    )

    mapping: Dict[str, int] = {}
    current_color = 0

    while len(mapping) < len(sorted_vertices):
        # Vertices assigned the current colour in this round
        colored_in_this_round: Set[str] = set()

        for v in sorted_vertices:
            if v in mapping:
                continue

            # Check if v is adjacent to any vertex already assigned current_color
            v_neighbors = graph.neighbors(v)
            if not colored_in_this_round.intersection(v_neighbors):
                mapping[v] = current_color
                colored_in_this_round.add(v)

        current_color += 1

    elapsed = time.perf_counter() - start_time
    num_colors = max(mapping.values()) + 1 if mapping else 0

    # Validate output
    is_valid = validate_colouring(graph, mapping)

    return ColouringResult(
        algorithm_name="Welsh–Powell",
        mapping=mapping,
        num_colors=num_colors,
        execution_time=elapsed,
        is_valid=is_valid,
    )

