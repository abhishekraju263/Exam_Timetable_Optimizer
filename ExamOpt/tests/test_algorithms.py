"""
Tests for Graph Colouring Algorithms
Covers requirements:
10. Correct Greedy Colouring
11. Correct Welsh–Powell Colouring
12. Correct DSATUR Colouring
13. No adjacent vertices receiving the same colour
Determinism for identical inputs
Known chromatic numbers:
- Complete graph K_5 -> chi = 5
- Even cycle C_4 -> chi = 2
- Odd cycle C_5 -> chi = 3
- Isolated vertices -> chi = 1
- Empty graph -> chi = 0
Multi-Objective Workload Optimizer preservation of chromatic number
"""

import pytest
from algorithms.graph_builder import ConflictGraph
from algorithms.greedy import greedy_colouring, validate_colouring
from algorithms.welsh_powell import welsh_powell_colouring
from algorithms.dsatur import dsatur_colouring
from optimization.workload_optimizer import optimize_workload_distribution


def create_complete_graph(n: int) -> ConflictGraph:
    """Helper: create complete graph K_n where all pairs are connected."""
    vertices = [f"V{i}" for i in range(1, n + 1)]
    g = ConflictGraph(vertices)
    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            g.add_edge(vertices[i], vertices[j])
    return g


def create_cycle_graph(n: int) -> ConflictGraph:
    """Helper: create cycle graph C_n."""
    vertices = [f"V{i}" for i in range(1, n + 1)]
    g = ConflictGraph(vertices)
    for i in range(n):
        u = vertices[i]
        v = vertices[(i + 1) % n]
        g.add_edge(u, v)
    return g


def test_empty_graph_colouring():
    """Colouring empty graph produces 0 colours and valid output."""
    g = ConflictGraph()
    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        res = algo(g)
        assert res.num_colors == 0
        assert res.mapping == {}
        assert res.is_valid is True
        assert res.execution_time >= 0.0


def test_isolated_vertices_colouring():
    """Colouring disconnected/isolated vertices requires exactly 1 colour."""
    g = ConflictGraph(["A", "B", "C", "D"])
    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        res = algo(g)
        assert res.num_colors == 1
        # All vertices can share colour 0
        assert set(res.mapping.values()) == {0}
        assert res.is_valid is True


def test_complete_graph_chromatic_number():
    """Complete graph K_5 has chromatic number chi(K_5) = 5."""
    g = create_complete_graph(5)
    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        res = algo(g)
        assert res.num_colors == 5
        # All 5 vertices must have distinct colours
        assert len(set(res.mapping.values())) == 5
        assert res.is_valid is True
        validate_colouring(g, res.mapping)


def test_even_cycle_chromatic_number():
    """Even cycle C_4 is bipartite with chromatic number chi(C_4) = 2."""
    g = create_cycle_graph(4)  # V1-V2-V3-V4-V1
    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        res = algo(g)
        assert res.num_colors == 2
        assert res.is_valid is True
        validate_colouring(g, res.mapping)


def test_odd_cycle_chromatic_number():
    """Odd cycle C_5 has chromatic number chi(C_5) = 3."""
    g = create_cycle_graph(5)
    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        res = algo(g)
        # Brelaz/DSATUR and Welsh-Powell always find 3 colours for C_5
        assert res.num_colors == 3
        assert res.is_valid is True
        validate_colouring(g, res.mapping)


def test_prompt_spec_example_colouring():
    """
    Test using prompt example graph:
    Vertices: DBMS, Mathematics, Python, Statistics
    Edges:
    Mathematics - Statistics
    Mathematics - Python
    Mathematics - DBMS
    Statistics - Python
    Python - DBMS
    
    Mathematics, Statistics, Python form a K3 triangle -> chi >= 3.
    DBMS is connected to Mathematics and Python, but NOT Statistics.
    So Statistics and DBMS can share a colour -> chi = 3.
    """
    g = ConflictGraph(["DBMS", "Mathematics", "Python", "Statistics"])
    g.add_edge("Mathematics", "Statistics")
    g.add_edge("Mathematics", "Python")
    g.add_edge("Mathematics", "DBMS")
    g.add_edge("Statistics", "Python")
    g.add_edge("Python", "DBMS")

    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        res = algo(g)
        assert res.num_colors <= 3
        assert res.is_valid is True
        validate_colouring(g, res.mapping)


def test_determinism_for_identical_inputs():
    """Verify that multiple runs of each algorithm produce identical mappings."""
    g = create_cycle_graph(6)
    for algo in [greedy_colouring, welsh_powell_colouring, dsatur_colouring]:
        first_run = algo(g).mapping
        for _ in range(5):
            subsequent_run = algo(g).mapping
            assert first_run == subsequent_run


def test_workload_optimizer_preserves_colour_count_and_invariants():
    """
    Verify that the multi-objective workload optimizer:
    - Never increases the number of colours.
    - Preserves zero conflict violations.
    """
    g = ConflictGraph(["A", "B", "C", "D", "E", "F"])
    # Form two separate triangles
    g.add_edge("A", "B")
    g.add_edge("B", "C")
    g.add_edge("A", "C")
    g.add_edge("D", "E")

    base = dsatur_colouring(g)
    optimized = optimize_workload_distribution(g, base)

    assert optimized.num_colors <= base.num_colors
    assert optimized.is_valid is True
    validate_colouring(g, optimized.mapping)

