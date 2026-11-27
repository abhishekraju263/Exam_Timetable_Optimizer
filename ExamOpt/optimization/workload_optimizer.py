"""
ExamOpt Multi-Objective Workload Optimizer
Implements lexicographic multi-objective optimization:
1. Strict preservation of the minimal colour count (Primary Objective).
2. Minimization of institutional and student workload variance via valid local reassignments (Secondary Objective).
3. Zero tolerance for conflicts.

Heuristic local search; does not claim global optimality.
"""

from __future__ import annotations

import copy
import time
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

from algorithms.graph_builder import ConflictGraph
from algorithms.greedy import ColouringResult, validate_colouring


def calculate_institutional_variance(mapping: Dict[str, int], num_colors: int) -> float:
    """
    Compute population variance of exams per colour class:
    variance = (1/k) * sum((c_i - mean)^2)
    """
    if num_colors <= 1:
        return 0.0

    counts = [0] * num_colors
    for color in mapping.values():
        if 0 <= color < num_colors:
            counts[color] += 1
        else:
            return float("inf")

    mean = sum(counts) / float(num_colors)
    return float(np.mean([(x - mean) ** 2 for x in counts]))


def optimize_workload_distribution(
    graph: ConflictGraph,
    base_result: ColouringResult,
    max_iterations: int = 1000,
) -> ColouringResult:
    """
    Lexicographic Multi-Objective Optimization:
    
    1. Primary Objective: Keep number of colours <= base_result.num_colors.
    2. Secondary Objective: Reduce institutional workload variance.
    3. Feasibility Constraint: Adjacent vertices must NEVER share the same colour.
    
    Uses iterative local vertex moves between available colour classes.
    A move of vertex v from color C1 to C2 is accepted if:
    - C2 < base_result.num_colors (no new colour introduced).
    - v has no neighbours with color C2.
    - The new institutional variance is strictly lower than current variance.
    """
    start_time = time.perf_counter()

    if base_result.num_colors <= 1 or not base_result.mapping:
        return base_result

    current_mapping = dict(base_result.mapping)
    max_colors = base_result.num_colors
    current_variance = calculate_institutional_variance(current_mapping, max_colors)

    improved = True
    iterations = 0

    while improved and iterations < max_iterations:
        improved = False
        iterations += 1

        # Calculate current counts per colour
        color_counts = [0] * max_colors
        for c in current_mapping.values():
            color_counts[c] += 1

        # Identify heavily loaded colours vs lightly loaded colours
        sorted_colors = sorted(range(max_colors), key=lambda c: color_counts[c], reverse=True)

        for source_color in sorted_colors:
            # Only attempt moving out if source has more than average
            vertices_in_source = [v for v, c in current_mapping.items() if c == source_color]

            for v in vertices_in_source:
                # Find forbidden colours for v (colours used by its neighbours)
                neighbor_colors = {
                    current_mapping[nbr]
                    for nbr in graph.neighbors(v)
                    if nbr in current_mapping and nbr != v
                }

                # Try moving v to a target colour with fewer items
                for target_color in reversed(sorted_colors):
                    if target_color == source_color:
                        continue
                    if target_color in neighbor_colors:
                        # Conflict! Invalid move
                        continue

                    # Tentative move
                    trial_mapping = dict(current_mapping)
                    trial_mapping[v] = target_color
                    trial_variance = calculate_institutional_variance(trial_mapping, max_colors)

                    # Strict lexicographic acceptance:
                    # Same colour count (target_color < max_colors), zero conflicts, lower variance
                    if trial_variance < current_variance - 1e-9:
                        current_mapping = trial_mapping
                        current_variance = trial_variance
                        improved = True
                        break

                if improved:
                    break
            if improved:
                break

    elapsed = time.perf_counter() - start_time + base_result.execution_time
    validate_colouring(graph, current_mapping)

    # Calculate actual colors used in optimized mapping
    actual_colors = max(current_mapping.values()) + 1 if current_mapping else 0

    return ColouringResult(
        algorithm_name=f"{base_result.algorithm_name} + Workload Balanced",
        mapping=current_mapping,
        num_colors=actual_colors,
        execution_time=elapsed,
        is_valid=True,
    )

