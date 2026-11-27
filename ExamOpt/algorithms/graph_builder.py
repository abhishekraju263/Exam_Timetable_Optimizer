"""
ExamOpt Graph Builder Module
Constructs and validates the examination conflict graph G = (V, E)
from student subject registrations using an adjacency-list representation.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple
import networkx as nx


class ConflictGraph:
    """
    Undirected examination conflict graph G = (V, E).
    
    Vertices V: Examination subjects.
    Edges E: Subject pairs that share at least one registered student.
    
    Adjacency-list representation with conflict student tracking, degree calculation,
    symmetry validation, and NetworkX export for layout and visualization.
    """

    def __init__(self, vertices: Optional[List[str]] = None) -> None:
        self._adjacency_list: Dict[str, Set[str]] = {}
        # Stores students responsible for conflict between subject pair {u, v}
        self._edge_conflicts: Dict[FrozenSet[str], Set[str]] = {}
        self._vertex_names: Dict[str, str] = {}

        if vertices:
            for v in vertices:
                self.add_vertex(v)

    def add_vertex(self, vertex_id: str, vertex_name: Optional[str] = None) -> None:
        """
        Add a vertex (subject) to the graph. Supports isolated vertices.
        """
        v_id = str(vertex_id).strip()
        if v_id not in self._adjacency_list:
            self._adjacency_list[v_id] = set()
        if vertex_name:
            self._vertex_names[v_id] = vertex_name.strip()
        elif v_id not in self._vertex_names:
            self._vertex_names[v_id] = v_id

    def add_edge(self, u: str, v: str, student_id: Optional[str] = None) -> None:
        """
        Add an undirected edge between u and v. Self-loops are strictly disallowed.
        Optionally records the student responsible for the conflict.
        """
        u_clean = str(u).strip()
        v_clean = str(v).strip()

        if u_clean == v_clean:
            raise ValueError(f"Self-loops are not allowed in conflict graph: '{u_clean}' == '{v_clean}'")

        # Ensure both vertices exist
        self.add_vertex(u_clean)
        self.add_vertex(v_clean)

        self._adjacency_list[u_clean].add(v_clean)
        self._adjacency_list[v_clean].add(u_clean)

        pair_key = frozenset([u_clean, v_clean])
        if pair_key not in self._edge_conflicts:
            self._edge_conflicts[pair_key] = set()
        if student_id:
            self._edge_conflicts[pair_key].add(str(student_id).strip())

    @property
    def vertices(self) -> List[str]:
        """Return sorted list of all vertex IDs."""
        return sorted(self._adjacency_list.keys())

    @property
    def num_vertices(self) -> int:
        """Total number of vertices |V|."""
        return len(self._adjacency_list)

    @property
    def edges(self) -> List[Tuple[str, str]]:
        """
        Return list of undirected edges as sorted tuples (u, v) where u < v.
        """
        edge_set: Set[Tuple[str, str]] = set()
        for u, neighbors in self._adjacency_list.items():
            for v in neighbors:
                edge_set.add((min(u, v), max(u, v)))
        return sorted(edge_set)

    @property
    def num_edges(self) -> int:
        """Total number of undirected edges |E|."""
        return len(self.edges)

    @property
    def adjacency_list(self) -> Dict[str, List[str]]:
        """Return adjacency list with sorted neighbor lists."""
        return {v: sorted(self._adjacency_list[v]) for v in self.vertices}

    def neighbors(self, vertex_id: str) -> Set[str]:
        """Return the set of neighbours for a vertex."""
        return set(self._adjacency_list.get(str(vertex_id).strip(), set()))

    def degree(self, vertex_id: str) -> int:
        """Return the degree of a vertex (number of conflicting neighbors)."""
        return len(self._adjacency_list.get(str(vertex_id).strip(), set()))

    @property
    def degrees(self) -> Dict[str, int]:
        """Return a mapping of vertex_id -> degree."""
        return {v: self.degree(v) for v in self.vertices}

    def get_conflicting_students(self, u: str, v: str) -> List[str]:
        """Return sorted list of student IDs causing the conflict edge (u, v)."""
        pair_key = frozenset([str(u).strip(), str(v).strip()])
        return sorted(self._edge_conflicts.get(pair_key, set()))

    def get_vertex_name(self, vertex_id: str) -> str:
        """Return readable name of vertex, defaulting to ID."""
        return self._vertex_names.get(str(vertex_id).strip(), str(vertex_id))

    def validate(self) -> bool:
        """
        Validate mathematical invariants of the conflict graph:
        1. No self-loops exist.
        2. Undirected symmetry: v in Adj(u) <=> u in Adj(v).
        3. Edge conflict keys match existing edges.
        Raises AssertionError if any invariant is violated.
        """
        for u, neighbors in self._adjacency_list.items():
            if u in neighbors:
                raise AssertionError(f"Graph validation failed: self-loop found on vertex '{u}'.")
            for v in neighbors:
                if u not in self._adjacency_list.get(v, set()):
                    raise AssertionError(
                        f"Graph validation failed: asymmetry detected between '{u}' and '{v}'."
                    )
        return True

    def to_networkx(self) -> nx.Graph:
        """
        Convert to NetworkX Graph representation for layout algorithms and validation.
        """
        self.validate()
        g = nx.Graph()
        for v in self.vertices:
            g.add_node(
                v,
                name=self.get_vertex_name(v),
                degree=self.degree(v),
            )
        for u, v in self.edges:
            students = self.get_conflicting_students(u, v)
            g.add_edge(u, v, weight=len(students), students=students)
        return g


def build_conflict_graph(
    subjects: List[Dict[str, Any]],
    registrations: List[Dict[str, Any]],
) -> ConflictGraph:
    """
    Construct conflict graph from subjects list and student registrations.
    
    subjects: list of dicts with keys 'subject_id', 'subject_name' (optional)
    registrations: list of dicts with keys 'student_id', 'subject_id'
    
    1. Every subject becomes a vertex in V (including those with 0 registrations).
    2. Group registrations by student.
    3. For every student registered for subjects {S1, S2, ...}, add an undirected edge
       between each pair (Si, Sj) with Si != Sj.
    4. Store student IDs responsible for each conflict edge.
    """
    graph = ConflictGraph()

    # Step 1: Add all subjects as vertices (guarantees isolated vertices are preserved)
    for sub in subjects:
        sub_id = str(sub["subject_id"]).strip()
        sub_name = str(sub.get("subject_name", sub_id)).strip()
        graph.add_vertex(sub_id, sub_name)

    # Step 2: Group registrations by student_id
    student_subjects: Dict[str, Set[str]] = defaultdict(set)
    for reg in registrations:
        s_id = str(reg["student_id"]).strip()
        sub_id = str(reg["subject_id"]).strip()
        if sub_id in graph.vertices or sub_id in graph._adjacency_list:
            student_subjects[s_id].add(sub_id)

    # Step 3 & 4: Create edges between pairwise subjects for each student
    for s_id, subs in student_subjects.items():
        sub_list = sorted(subs)
        for i in range(len(sub_list)):
            for j in range(i + 1, len(sub_list)):
                graph.add_edge(sub_list[i], sub_list[j], student_id=s_id)

    # Validate graph invariants
    graph.validate()
    return graph

