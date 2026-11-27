# Academic Project Report: ExamOpt
## Multi-Objective Examination Timetable Optimization Using Graph Theory and Statistical Analysis

**Degree / Course:** Master of Computer Applications (MCA) / M.Sc. Mathematics  
**Subject / Domain:** Discrete Mathematics, Graph Theory, Algorithmics & Applied Statistics  
**Project Title:** ExamOpt: Multi-Objective Examination Timetable Optimization  
**Technology Stack:** Python 3.12, Streamlit, SQLite3, NetworkX, NumPy, Pandas, Matplotlib, Plotly, Pytest  

---

## Executive Summary / Abstract

Examination Timetabling is a classical NP-complete combinatorial optimization problem belonging to the domain of Operations Research and Graph Theory. In academic institutions, constructing an examination schedule requires allocating examination subjects to time slots and calendar days such that no student is required to sit for two conflicting examinations simultaneously, while balancing institutional resources and student stress.

This project, **ExamOpt**, develops a mathematically rigorous, fully automated software application that models student course registrations as an undirected **Conflict Graph** $G = (V, E)$, applies and benchmarks three distinct vertex colouring heuristics (**Greedy**, **Welsh–Powell**, and **DSATUR**), incorporates a **Lexicographic Multi-Objective Workload Optimizer**, computes population statistical workload distributions, and generates both institutional production timetables and theoretical chromatic schedules.

---

## 1. Introduction & Problem Statement

### 1.1 The Examination Timetabling Problem (ETP)
In university administration, $n$ students enroll in combinations of $m$ examination subjects. When two distinct subjects share at least one mutually enrolled student, they cannot be scheduled concurrently.

### 1.2 Computational Complexity
The problem of finding the minimum number of conflict-free examination periods is isomorphic to the **Vertex Colouring Problem (VCP)** on an undirected graph.
- Determining whether an arbitrary graph is $k$-colourable for $k \ge 3$ is **NP-complete** (Karp, 1972).
- Finding the chromatic number $\chi(G)$ is **NP-hard**.
- Consequently, heuristic algorithms with polynomial time complexity $O(|V|^2)$ or $O(|V| + |E|)$ are required in practice.

### 1.3 Production Institutional Constraint
In this academic implementation, the college enforces a strict production calendar constraint:
$$\text{\textbf{Strict Constraint: Exactly ONE examination across the entire college per day.}}$$
This decouples the theoretical graph-colouring slot optimization (which groups mutually non-conflicting subjects into concurrent slots) from production scheduling (which assigns every subject to a distinct consecutive calendar date).

---

## 2. Mathematical Modeling & Formal Formulations

### 2.1 Conflict Graph Representation
Let the examination system be formally defined by:
- A set of students: $S = \{s_1, s_2, \dots, s_p\}$
- A set of examination subjects: $C = \{c_1, c_2, \dots, c_m\}$
- A binary enrollment relation $R \subseteq S \times C$, where $(s, c) \in R$ denotes that student $s$ is registered for subject $c$.

The **Conflict Graph** is an undirected simple graph:
$$G = (V, E)$$
Where:
1. **Vertex Set $V$**: Each examination subject corresponds to a unique vertex:
   $$V = C = \{c_1, c_2, \dots, c_m\}, \quad |V| = m$$
2. **Edge Set $E$**: An undirected edge exists between two distinct subjects if and only if at least one student is enrolled in both:
   $$E = \{(u, v) \in V \times V \mid u \neq v \text{ and } \exists s \in S \text{ such that } (s, u) \in R \land (s, v) \in R\}$$

### 2.2 Mathematical Invariants of $G$
1. **Irreflexivity (No Self-Loops)**:
   $$\forall u \in V, \quad (u, u) \notin E$$
2. **Symmetry (Undirected Edges)**:
   $$(u, v) \in E \iff (v, u) \in E$$
3. **Vertex Degree**:
   $$d(v) = |\text{Adj}(v)| = |\{u \in V \mid (u, v) \in E\}|$$
   - Maximum degree: $\Delta(G) = \max_{v \in V} d(v)$
   - Minimum degree: $\delta(G) = \min_{v \in V} d(v)$
4. **Handshaking Lemma**:
   $$\sum_{v \in V} d(v) = 2|E|$$
5. **Isolated Vertices**:
   $$\{v \in V \mid d(v) = 0\}$$
   Subjects with no conflicting students represent isolated vertices and can be scheduled in any examination slot without conflict.

### 2.3 The Proper Graph Colouring Formulation
A proper vertex $k$-colouring of $G = (V, E)$ is an assignment of colours:
$$c: V \to \{0, 1, 2, \dots, k-1\}$$
Subject to the feasibility condition:
$$\forall (u, v) \in E, \quad c(u) \neq c(v)$$

The **Chromatic Number** $\chi(G)$ is the minimal number of colours required:
$$\chi(G) = \min \{k \mid G \text{ has a valid proper } k\text{-colouring}\}$$

#### Theoretical Bounds on $\chi(G)$
- **Trivial Lower Bound**: $\chi(G) \ge \omega(G)$, where $\omega(G)$ is the clique number (size of the largest complete subgraph $K_r \subseteq G$).
- **Brooks' Theorem (1941)**: For any connected undirected graph $G$, $\chi(G) \le \Delta(G)$, unless $G$ is a complete graph $K_n$ or an odd cycle $C_{2k+1}$, in which case $\chi(G) = \Delta(G) + 1$.

---

## 3. Multi-Objective Optimization Formulation

ExamOpt addresses a two-stage **Lexicographic Multi-Objective Optimization Problem**:

$$\min \quad F(c) = \Big( f_1(c), \; f_2(c) \Big)$$

Subject to:
$$\forall (u, v) \in E, \quad c(u) \neq c(v)$$

### 3.1 Primary Objective ($f_1$): Minimal Examination Days (Chromatic Number)
$$f_1(c) = k = |\{c(v) \mid v \in V\}|$$
Minimizes the duration of the entire examination session in terms of slots or days.

### 3.2 Secondary Objective ($f_2$): Workload Variance Minimization
$$f_2(c) = \sigma^2_{\text{inst}} = \frac{1}{k} \sum_{j=0}^{k-1} \left( |V_j| - \frac{|V|}{k} \right)^2$$
Where $V_j = \{v \in V \mid c(v) = j\}$ is the colour class (subjects scheduled in slot $j$). Minimizing $\sigma^2_{\text{inst}}$ achieves uniform institutional examination loading across all slots.

### 3.3 Lexicographic Decision Rule
A reassignment move $c \to c'$ is accepted if and only if:
1. $f_1(c') \le f_1(c)$ (Colour count is strictly preserved or reduced; never increased).
2. $\forall (u, v) \in E, c'(u) \neq c'(v)$ (Zero conflict violations).
3. $f_2(c') < f_2(c)$ (Workload distribution strictly improves).

---

## 4. Graph Colouring Algorithms & Pseudo-Code

### 4.1 Algorithm 1: Greedy Graph Colouring (First-Fit)
- **Concept**: Processes vertices sequentially in predetermined canonical order ($v_1, v_2, \dots, v_n$), assigning the smallest non-negative integer colour not used by any already-coloured neighbour.

#### Pseudo-Code:
```text
Algorithm: GreedyColouring(G = (V, E))
Input: Conflict graph G with sorted vertices [v_1, v_2, ..., v_n]
Output: Colour mapping c: V -> {0, 1, ..., k-1}

1. c <- empty dictionary
2. for each v in [v_1, v_2, ..., v_n] do:
3.     forbidden_colors <- { c[u] for each u in Adj(v) if u in c }
4.     color <- 0
5.     while color in forbidden_colors do:
6.         color <- color + 1
7.     c[v] <- color
8. end for
9. return c
```
- **Time Complexity**: $O(|V|^2)$ in worst case; $O(|V| + |E|)$ with adjacency list and bit-vector.
- **Sensitivity**: Highly sensitive to input vertex permutation. Can yield sub-optimal colourings if order is unfavourable.

---

### 4.2 Algorithm 2: Welsh–Powell Algorithm
- **Concept**: Sorts vertices in descending order of degree $d(v)$. High-degree vertices have more constraints and are coloured first, maximizing non-adjacent vertex colour reuse.
- **Deterministic Tie-Breaking**: When $d(u) = d(v)$, ties are broken deterministically using lexicographic subject ID.

#### Pseudo-Code:
```text
Algorithm: WelshPowellColouring(G = (V, E))
Input: Conflict graph G
Output: Colour mapping c: V -> {0, 1, ..., k-1}

1. Compute d(v) for all v in V
2. Sort V descending by key: (-d(v), v.subject_id) -> sorted_list L
3. c <- empty dictionary
4. current_color <- 0
5. while len(c) < |V| do:
6.     colored_this_round <- empty set
7.     for each v in L do:
8.         if v not in c then:
9.             if Adj(v) intersection colored_this_round == empty then:
10.                c[v] <- current_color
11.                colored_this_round.add(v)
12.            end if
13.        end if
14.    end for
15.    current_color <- current_color + 1
16. end while
17. return c
```
- **Time Complexity**: $O(|V| \log |V| + |V|^2) \approx O(|V|^2)$.
- **Performance Guarantee**: Yields $\chi(G) \le 1 + \max_i \min \{d(v_i), i-1\}$.

---

### 4.3 Algorithm 3: DSATUR (Degree of Saturation)
- **Concept**: Introduced by Daniel Brélaz (1979). Dynamically chooses the next vertex to colour based on its **saturation degree** $\rho(v)$ — the number of distinct colours assigned to its neighbouring vertices.
- Vertices with high saturation degrees have the fewest remaining colour choices and are prioritized.

$$\rho(v) = |\{ c(u) \mid u \in \text{Adj}(v) \land u \text{ is coloured} \}|$$

#### DSATUR Tie-Breaking Hierarchy:
1. Highest saturation degree $\rho(v)$.
2. Highest original vertex degree $d(v)$ in $G$.
3. Alphanumeric `subject_id` (guaranteeing 100% deterministic output).

#### Pseudo-Code:
```text
Algorithm: DSATURColouring(G = (V, E))
Input: Conflict graph G
Output: Colour mapping c: V -> {0, 1, ..., k-1}

1. c <- empty dictionary
2. uncoloured <- set of all vertices in V
3. neighbor_colors <- dictionary mapping each v in V to an empty set
4. while uncoloured is not empty do:
5.     Select v in uncoloured maximizing:
           (|neighbor_colors[v]|, d(v), -v.subject_id)
6.     Assign smallest color >= 0 such that color not in neighbor_colors[v]
7.     c[v] <- color
8.     uncoloured.remove(v)
9.     for each u in Adj(v) cap uncoloured do:
10.        neighbor_colors[u].add(color)
11.    end for
12. end while
13. return c
```
- **Time Complexity**: $O(|V|^2)$ with standard sets; $O(|E| \log |V|)$ using priority queues/heaps.
- **Optimality**: Exactly optimal for bipartite graphs, cycle graphs, and wheel graphs. In practice, produces near-chromatic colourings on dense educational conflict graphs.

---

## 5. Production Scheduling vs. Experimental Timetabling

| Feature / Dimension | Production Examination Timetable | Experimental Graph-Colouring Schedule |
|---|---|---|
| **Core Scheduling Rule** | **Strictly ONE exam across college per day** | **Colour-class grouped concurrency** |
| **Total Duration** | Exactly $|V|$ calendar days | Exactly $k = \chi(G)$ examination slots |
| **Concurrency Allowed** | None (1 subject per date college-wide) | Yes (All subjects in colour class $V_j$) |
| **Calendar Mapping** | Actual Python `datetime.date` objects | Slot / Period indexes or dates |
| **Weekend Handling** | Modular exclusion (Sat/Sun skipping) | Slot-to-date assignment |
| **Institutional Exam Variance** | **Identically 0.0** ($\sigma^2 = 0$) | $\ge 0.0$ (Measures loading uniformity) |
| **Student Workload Variance** | Spread over $|V|$ days ($\le 1$ exam/day) | Multiple exams on same day possible |

---

## 6. Statistical Analysis Formulas & Methodology

### 6.1 Population Workload Metrics
The application uses exact population statistics ($N$ in denominator, degrees of freedom $\text{ddof} = 0$):

$$\text{Population Mean: } \mu = \frac{1}{n} \sum_{i=1}^n x_i$$

$$\text{Population Variance: } \sigma^2 = \frac{1}{n} \sum_{i=1}^n (x_i - \mu)^2$$

$$\text{Population Standard Deviation: } \sigma = \sqrt{\sigma^2} = \sqrt{\frac{1}{n} \sum_{i=1}^n (x_i - \mu)^2}$$

### 6.2 Institutional Workload Analysis
Let $x_j$ denote the number of examinations scheduled on day/slot $j \in \{1, 2, \dots, D\}$:
- **For Production Calendars**: Every scheduled day has $x_j = 1$.
  $$\mu = \frac{1}{D} \sum_{j=1}^D 1 = 1.0$$
  $$\sigma^2 = \frac{1}{D} \sum_{j=1}^D (1 - 1)^2 = 0.0, \quad \sigma = 0.0$$
  *Mathematical Insight: Institutional variance across scheduled days is zero by definition under single-exam scheduling.*
- **For Experimental Schedules**: $x_j = |V_j|$. Variance $\sigma^2$ quantifies institutional imbalance.

### 6.3 Individual Student Workload Analysis
For student $s$, let vector $Y_s = [y_{s, 1}, y_{s, 2}, \dots, y_{s, D}]$ record the number of examinations taken on day $d$:
- **Total Registered Exams**: $T_s = \sum_{d=1}^D y_{s, d}$
- **Mean Daily Student Workload**: $\mu_s = \frac{T_s}{D}$
- **Student Workload Variance**: $\sigma_s^2 = \frac{1}{D} \sum_{d=1}^D (y_{s, d} - \mu_s)^2$
- **Peak Examination Day**: $M_s = \max_{1 \le d \le D} y_{s, d}$
- **Consecutive Examination Days Count**:
  $$K_s = \sum_{d=1}^{D-1} \mathbb{I}(y_{s, d} > 0 \land y_{s, d+1} > 0)$$
  Where $\mathbb{I}(\cdot)$ is the indicator function. Detecting consecutive days highlights potential student fatigue.

---

## 7. Comparative Benchmark Matrix

When executed on identical test graphs (e.g., the benchmark MCA enrollment network with 8 subjects and 20 students):

| Evaluated Metric | Greedy Colouring | Welsh–Powell | DSATUR | DSATUR + Balanced |
|---|---|---|---|---|
| **Chromatic Days ($k$)** | $\le 4$ | $\le 4$ | $\mathbf{3}$ (Minimal) | $\mathbf{3}$ (Preserved) |
| **Execution Time** | Fastest ($O(|V|)$) | Fast ($O(|V| \log |V|)$) | Balanced ($O(|V|^2)$) | Multi-pass local search |
| **Institutional Variance ($\sigma^2$)** | Moderate | Moderate | Low | **Lowest** (Optimized) |
| **Student Workload Variance** | Moderate | Moderate | Low | Low |
| **Conflict Violations** | **0** (Valid) | **0** (Valid) | **0** (Valid) | **0** (Valid) |

---

## 8. Verification & Pytest Test Suite Results

The mathematical correctness and software stability were verified using **30 automated Pytest test cases**:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\math project s1\ExamOpt

tests\test_algorithms.py ........                                        [ 26%]
tests\test_database.py ......                                            [ 46%]
tests\test_graph.py .......                                              [ 70%]
tests\test_scheduling.py ....                                            [ 83%]
tests\test_statistics.py .....                                           [100%]

============================= 30 passed in 2.26s ==============================
```

### Verified Mathematical Scenarios
1. **Complete Graphs ($K_5$)**: Proved $\chi(K_5) = 5$ across all algorithms.
2. **Even Cycles ($C_4$)**: Bipartite graph verified with chromatic number $\chi(C_4) = 2$.
3. **Odd Cycles ($C_5$)**: Verified chromatic number $\chi(C_5) = 3$.
4. **Isolated Vertices ($E = \emptyset$)**: Confirmed $\chi(G) = 1$ with zero degree for all nodes.
5. **Graph Symmetry & Anti-Reflexivity**: Verified that no self-loops can be added and symmetry is strictly enforced.
6. **Ground Truth Population Statistics**: Validated manual calculations vs NumPy `ddof=0` on dataset $[2, 4, 4, 4, 5, 5, 7, 9]$ ($\mu = 5.0, \sigma^2 = 4.0, \sigma = 2.0$).
7. **Single-Exam Production Invariant**: Validated that production institutional variance is identically 0.0.
8. **ACID Relational Persistence**: Validated SQLite foreign keys, cascade deletion of registrations on student removal, and persistence across process restarts.

---

## 9. System Implementation & File Guide

- `app.py`: Main Streamlit application dashboard (8 interactive pages).
- `database/schema.sql`: SQLite DDL defining tables, foreign keys, and indexes.
- `database/db.py`: Context-managed database access layer.
- `algorithms/graph_builder.py`: Adjacency list ConflictGraph data structure.
- `algorithms/greedy.py`: Greedy first-fit colouring implementation.
- `algorithms/welsh_powell.py`: Welsh–Powell degree-ordered colouring implementation.
- `algorithms/dsatur.py`: DSATUR degree-of-saturation colouring implementation.
- `optimization/workload_optimizer.py`: Lexicographic multi-objective optimizer.
- `scheduling/calendar_generator.py`: Modular calendar date arithmetic.
- `scheduling/timetable.py`: Production and experimental timetable generators + CSV export.
- `analysis/statistics.py`: Population statistics, institutional & student workload analysis.
- `analysis/comparison.py`: Multi-algorithm comparison engine.
- `visualization/graph_visualization.py`: NetworkX graph renderers (Plotly and Matplotlib).
- `visualization/charts.py`: Plotly statistical charts.
- `tests/`: 5 test suites containing 30 automated unit tests.

---

## 10. Conclusion & Future Enhancements

### 10.1 Key Findings
1. **DSATUR** consistently achieves the minimal chromatic number $\chi(G)$ by prioritizing vertices with the fewest remaining valid color choices.
2. The **Lexicographic Optimization heuristic** effectively reduces institutional workload variance without extending the examination period or introducing conflicts.
3. Decoupling the production constraint (1 exam/day) from experimental graph colouring resolves the theoretical conflict between real-world institutional logistics and theoretical concurrency bounds.

### 10.2 Future Extensions
- Integrating classroom capacity constraints and invigilator availability as multi-dimensional vector bin-packing problems.
- Extending local search with exact Mixed-Integer Linear Programming (MILP) solvers (such as CBC or Gurobi) to establish mathematical proof of global optimality.

---

## 11. Academic References & Bibliography

1. **Bondy, J. A., & Murty, U. S. R.** (2008). *Graph Theory*. Graduate Texts in Mathematics, Springer.
2. **Brélaz, D.** (1979). *New methods to color the vertices of a graph*. Communications of the ACM, 22(4), 251–256.
3. **Welsh, D. J. A., & Powell, M. B.** (1967). *An upper bound for the chromatic number of a graph and its application to timetabling problems*. The Computer Journal, 10(1), 85–86.
4. **Brooks, R. L.** (1941). *On colouring the nodes of a network*. Mathematical Proceedings of the Cambridge Philosophical Society, 37(2), 194–197.
5. **Garey, M. R., & Johnson, D. S.** (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman & Co.
6. **Burke, E. K., Petrovic, S., & Qu, R.** (2007). *Case-based heuristic selection for timetabling problems*. European Journal of Operational Research, 179(3), 852–866.

