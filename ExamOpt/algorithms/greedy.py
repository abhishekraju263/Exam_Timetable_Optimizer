"""
ExamOpt Greedy Graph Colouring Algorithm
Implements deterministic first-fit greedy colouring on a ConflictGraph.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
from algorithms.graph_builder import ConflictGraph


class ColouringResult:
    """
    Standardized result structure for graph colouring algorithms.
    """

    def __init__(
        self,
        algorithm_name: str,
        mapping: Dict[str, int],
        num_colors: int,
        execution_time: float,
        is_valid: bool = True,
    ) -> None:
        self.algorithm_name = algorithm_name
        self.mapping = mapping
        self.num_colors = num_colors
        self.execution_time = execution_time
        self.is_valid = is_valid

    @property
    def color_classes(self) -> Dict[int, List[str]]:
        """Group vertices by their assigned colour."""
        classes: Dict[int, List[str]] = {c: [] for c in range(self.num_colors)}
        for v, c in self.mapping.items():
            if c in classes:
                classes[c].append(v)
            else:
                classes[c] = [v]
        for c in classes:
            classes[c].sort()
        return classes

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm": self.algorithm_name,
            "mapping": self.mapping,
            "num_colors": self.num_colors,
            "execution_time_sec": self.execution_time,
            "execution_time_ms": self.execution_time * 1000.0,
            "is_valid": self.is_valid,
        }


def validate_colouring(graph: ConflictGraph, mapping: Dict[str, int]) -> bool:
    """
    Verify that no adjacent vertices receive the same colour.
    Raises ValueError on conflict.
    """
    for u, v in graph.edges:
        c_u = mapping.get(u)
        c_v = mapping.get(v)
        if c_u is not None and c_v is not None and c_u == c_v:
            raise ValueError(
                f"Conflict violation: adjacent subjects '{u}' and '{v}' share color {c_u}."
            )
    return True


def greedy_colouring(
    graph: ConflictGraph,
    vertex_order: Optional[List[str]] = None,
) -> ColouringResult:
    """
    Greedy Graph Colouring:
    1. Take vertices in their input order (default: sorted subject IDs for determinism).
    2. Examine already coloured neighbouring vertices.
    3. Assign the smallest available colour (0, 1, 2, ...).
    4. Repeat until all vertices are coloured.
    """
    start_time = time.perf_counter()

    order = list(vertex_order) if vertex_order is not None else sorted(graph.vertices)
    mapping: Dict[str, int] = {}

    for v in order:
        # Find colours already used by neighbours of v
        neighbor_colors = {
            mapping[neighbor]
            for neighbor in graph.neighbors(v)
            if neighbor in mapping
        }

        # Find the smallest available non-negative integer colour
        color = 0
        while color in neighbor_colors:
            color += 1

        mapping[v] = color

    elapsed = time.perf_counter() - start_time
    num_colors = max(mapping.values()) + 1 if mapping else 0

    # Validate output
    is_valid = validate_colouring(graph, mapping)

    return ColouringResult(
        algorithm_name="Greedy",
        mapping=mapping,
        num_colors=num_colors,
        execution_time=elapsed,
        is_valid=is_valid,
    )

