# ExamOpt: Multi-Objective Examination Timetable Optimization

An academic MCA project demonstrating the practical integration of **Graph Theory**, **Algorithm Design**, **Multi-Objective Optimization**, and **Statistical Analysis** for higher-education examination timetabling.

Built with **Python 3.12**, **Streamlit**, **SQLite**, **NetworkX**, **Pandas**, **NumPy**, **Matplotlib**, and **Plotly**.

---

## 📑 Table of Contents

1. [Project Overview](#project-overview)
2. [Key Distinctions & Constraints](#key-distinctions--constraints)
3. [Architecture & Project Structure](#architecture--project-structure)
4. [Technology Stack](#technology-stack)
5. [Database Design](#database-design)
6. [Graph Theory & Conflict Graph Construction](#graph-theory--conflict-graph-construction)
7. [Graph Colouring Algorithms](#graph-colouring-algorithms)
   - [Algorithm 1: Greedy Colouring](#algorithm-1-greedy-colouring)
   - [Algorithm 2: Welsh–Powell](#algorithm-2-welshpowell)
   - [Algorithm 3: DSATUR](#algorithm-3-dsatur)
   - [Lexicographic Multi-Objective Optimization](#lexicographic-multi-objective-optimization)
8. [Statistical Analysis Methodology](#statistical-analysis-methodology)
   - [Institutional Workload Analysis](#institutional-workload-analysis)
   - [Student Workload Analysis](#student-workload-analysis)
9. [Installation & Setup](#installation--setup)
10. [Running the Application](#running-the-application)
11. [Running Automated Tests](#running-automated-tests)

---

## 1. Project Overview

Examination timetabling in academic institutions presents a classical NP-hard scheduling challenge. ExamOpt models student-subject enrollments as an undirected **Conflict Graph** $G = (V, E)$, where each vertex represents an examination subject, and an undirected edge represents a scheduling conflict (at least one shared student).

The application:
1. Automatically constructs and visualizes the conflict graph from student course registrations.
2. Manually implements and benchmarks three graph colouring heuristics: **Greedy**, **Welsh–Powell**, and **DSATUR**.
3. Employs a **Lexicographic Multi-Objective Optimization** heuristic to balance institutional and student workloads without increasing examination duration.
4. Generates both production examination calendars and experimental graph-colouring schedules.
5. Computes population statistical metrics (mean, population variance $\sigma^2$, and population standard deviation $\sigma$) for both institutional and individual student workloads.
6. Exports examination schedules as CSV.

---

## 2. Key Distinctions & Constraints

### Strict Production Scheduling Constraint
- **ONE Examination per College per Day**: Across the entire college, exactly one examination is scheduled on any given calendar date.
- The administrator selects an actual calendar starting date. Consecutive calendar dates (with optional weekend exclusion) are automatically assigned.
- **Statistical Invariant**: Under this constraint, every scheduled day has an examination count of $x_i = 1$. Consequently, the institutional examination-count variance across examination days is **mathematically zero** ($\sigma^2 = 0.0$).

### Experimental Graph-Colouring Schedules
- Graph colouring groups mutually non-conflicting subjects into minimum colour classes ($k$ colours).
- Total scheduled days equal the chromatic upper bound $\chi(G) \le k$.
- Multiple non-conflicting examinations occur on the same day/slot, allowing institutions to explore theoretical concurrency bounds and evaluate institutional exam concentration variance.

---

## 3. Architecture & Project Structure

```
ExamOpt/
│
├── app.py                         # Streamlit multi-page dashboard application
├── requirements.txt               # Pinned project dependencies
├── README.md                      # Comprehensive academic documentation
│
├── database/
│   ├── __init__.py
│   ├── db.py                      # SQLite connection & parameterized CRUD layer
│   ├── schema.sql                 # SQLite schema with foreign key constraints
│   └── examopt.db                 # Persistent SQLite database file
│
├── algorithms/
│   ├── __init__.py
│   ├── graph_builder.py           # ConflictGraph G=(V,E) adjacency list & builder
│   ├── greedy.py                  # Greedy graph colouring algorithm
│   ├── welsh_powell.py            # Welsh–Powell degree-ordered colouring
│   └── dsatur.py                  # DSATUR saturation-degree colouring
│
├── scheduling/
│   ├── __init__.py
│   ├── calendar_generator.py      # Date arithmetic with modular weekend filtering
│   └── timetable.py               # Production & experimental timetable generators + CSV export
│
├── optimization/
│   ├── __init__.py
│   └── workload_optimizer.py      # Lexicographic multi-objective workload balancer
│
├── analysis/
│   ├── __init__.py
│   ├── statistics.py              # Population statistics, institutional & student metrics
│   └── comparison.py              # Multi-algorithm comparative benchmark engine
│
├── visualization/
│   ├── __init__.py
│   ├── graph_visualization.py     # Plotly interactive & Matplotlib graph renderers
│   └── charts.py                  # Plotly degree, comparison, and workload charts
│
└── tests/
    ├── __init__.py
    ├── test_graph.py              # Graph symmetry, edge counts, isolated vertices
    ├── test_algorithms.py         # Algorithm correctness, chromatic numbers, determinism
    ├── test_statistics.py         # Statistical formulas, population variance, student metrics
    ├── test_scheduling.py         # Calendar generation, 1-exam-per-day, CSV export
    └── test_database.py           # Foreign keys, cascades, persistence, sample loader
```

---

## 4. Technology Stack

- **Python 3.11+** (Tested on Python 3.12.7)
- **Streamlit**: Web application dashboard and reactive interactive interface.
- **SQLite3**: ACID-compliant relational persistence with foreign-key enforcement.
- **Pandas**: Structured table management and CSV formatting.
- **NumPy**: Verified population variance and standard deviation calculations.
- **NetworkX**: Conflict graph data representation, validation, and layout generation.
- **Matplotlib**: Static publication-ready graph plots.
- **Plotly**: Interactive graph exploration, hover tooltips, and statistical charts.
- **Pytest**: Automated test suite covering graph theory and scheduling invariants.

---

## 5. Database Design

ExamOpt uses SQLite with foreign keys enforced on every connection (`PRAGMA foreign_keys = ON;`) and parameterized queries to prevent SQL injection.

### Schema Specifications

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    student_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subjects (
    subject_id TEXT PRIMARY KEY,
    subject_name TEXT NOT NULL,
    duration REAL DEFAULT 3.0
);

CREATE TABLE IF NOT EXISTS registrations (
    registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    subject_id TEXT NOT NULL,
    UNIQUE(student_id, subject_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS timetables (
    timetable_id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id TEXT NOT NULL,
    examination_date TEXT NOT NULL,
    algorithm TEXT,
    schedule_type TEXT,
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
);
```

---

## 6. Graph Theory & Conflict Graph Construction

### Mathematical Model
The examination conflict graph is defined as an undirected simple graph:
$$G = (V, E)$$

- **Vertex Set $V$**: Set of all examination subjects.
- **Edge Set $E$**: Set of conflicting subject pairs:
  $$(u, v) \in E \iff \exists \text{ student } s \text{ such that } s \text{ is registered for both } u \text{ and } v$$

### Properties & Invariants
1. **Adjacency-List Representation**: Efficient neighbour lookup $\text{Adj}(u) \subseteq V$.
2. **No Self-Loops**: $\forall u \in V, (u, u) \notin E$.
3. **Undirected Symmetry**: $v \in \text{Adj}(u) \iff u \in \text{Adj}(v)$.
4. **Isolated Vertices**: Subjects with no student registrations or whose enrolled students take only that single subject have $\text{degree}(u) = 0$. They are preserved in $V$.
5. **Conflict Tracking**: The system records the exact list of student IDs causing each edge $(u, v)$.

---

## 7. Graph Colouring Algorithms

All three graph colouring algorithms are manually implemented from fundamental graph theory principles without relying on built-in colouring functions.

### Algorithm 1: Greedy Colouring
1. Iterate over vertices in input order (sorted by `subject_id` for deterministic execution).
2. Examine the colours already assigned to adjacent neighbours.
3. Assign the smallest available non-negative integer colour $c \in \{0, 1, 2, \dots\}$.
4. Repeat until all vertices are coloured.

### Algorithm 2: Welsh–Powell
1. Compute the degree $d(v) = |\text{Adj}(v)|$ for every vertex $v \in V$.
2. Sort vertices in descending order of degree: $\text{key} = (-d(v), \text{subject\_id})$.
3. Assign colour $c = 0$.
4. For an uncoloured vertex in sorted order, assign colour $c$.
5. Traverse remaining uncoloured vertices; assign colour $c$ to any vertex not adjacent to any vertex already assigned colour $c$.
6. Increment $c \leftarrow c + 1$ and repeat until all vertices are coloured.

### Algorithm 3: DSATUR (Degree of Saturation)
1. Initialize all vertices as uncoloured.
2. Saturation degree $\rho(v)$ is defined as the number of distinct colours assigned to coloured neighbours of $v$:
   $$\rho(v) = |\{ c(u) : u \in \text{Adj}(v) \text{ and } u \text{ is coloured} \}|$$
3. Select an uncoloured vertex with the maximal saturation degree $\rho(v)$.
4. Break saturation ties by selecting the vertex with the highest degree $d(v)$.
5. Break remaining ties deterministically using alphanumeric `subject_id`.
6. Assign the smallest available colour not present in $\text{Adj}(v)$.
7. Update saturation degrees of all uncoloured neighbours.
8. Repeat until all vertices are coloured.

### Lexicographic Multi-Objective Optimization
ExamOpt implements a lexicographic local search:
1. **Primary Objective**: Preserve or minimize the chromatic number $k = \chi(G)$.
2. **Secondary Objective**: Minimize institutional workload variance $\sigma^2_{\text{inst}}$.
3. **Feasibility Constraint**: Zero conflict violations ($\forall (u, v) \in E, c(u) \neq c(v)$).

A local vertex move from an over-loaded colour class to an under-loaded colour class is accepted if and only if:
$$\chi(G_{\text{new}}) \le k \quad \land \quad \text{Violations} = 0 \quad \land \quad \sigma^2_{\text{new}} < \sigma^2_{\text{current}}$$

*Note: Heuristic local improvement does not claim global optimality unless an exact branch-and-bound solver is executed.*

---

## 8. Statistical Analysis Methodology

### Institutional Workload Analysis
Let $X = [x_1, x_2, \dots, x_k]$ represent the number of examinations scheduled on each examination day/slot:

$$\text{Mean: } \mu = \frac{1}{k} \sum_{i=1}^k x_i$$

$$\text{Population Variance: } \sigma^2 = \frac{1}{k} \sum_{i=1}^k (x_i - \mu)^2$$

$$\text{Population Standard Deviation: } \sigma = \sqrt{\sigma^2}$$

- **Production Timetables**: Exactly 1 exam per day college-wide $\implies x_i = 1, \forall i$. Mean is $1.0$, population variance is $0.0$, and standard deviation is $0.0$.
- **Experimental Timetables**: Variance measures how evenly subjects are distributed across examination slots.

### Student Workload Analysis
For each student $s$, let $Y_s = [y_{s, 1}, y_{s, 2}, \dots, y_{s, D}]$ be their daily examination count across the $D$ scheduled examination days:

$$\text{Student Mean: } \mu_s = \frac{\text{Total Registered Exams}}{D}$$

$$\text{Student Variance: } \sigma_s^2 = \frac{1}{D} \sum_{d=1}^D (y_{s, d} - \mu_s)^2$$

$$\text{Student Standard Deviation: } \sigma_s = \sqrt{\sigma_s^2}$$

- **Maximum Daily Workload**: $\max_{d} y_{s, d}$ (In production schedules, this is always $\le 1$).
- **Consecutive Exam Days**: Count of adjacent days where $y_{s, d} > 0$ and $y_{s, d+1} > 0$.

---

## 9. Installation & Setup

### Prerequisites
- Python 3.11 or higher
- Git (optional)

### Setup Instructions
1. Clone or navigate to the project directory:
   ```bash
   cd ExamOpt
   ```

2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 10. Running the Application

Launch the Streamlit web application:

```bash
streamlit run app.py
```

The application will open automatically in your browser at `http://localhost:8501`.

### Getting Started in the App
1. Click **"📥 Load Sample Dataset"** in the sidebar to populate 20 students, 8 subjects, and realistic course registrations.
2. Navigate to **"5. Conflict Graph"** to inspect the generated network and conflict statistics.
3. Open **"6. Generate Timetable"** to create a production schedule (1 exam/day) with CSV export.
4. Open **"7. Algorithm Comparison"** to review the benchmark matrix comparing Greedy, Welsh–Powell, and DSATUR.
5. Open **"8. Statistical Analysis"** to inspect institutional distributions and individual student workload metrics.

---

## 11. Running Automated Tests

Run the full automated test suite using Pytest:

```bash
python -m pytest tests/ -v
```

### Verified Test Cases
- ✅ Two subjects sharing one student generates an edge.
- ✅ Multiple subjects sharing different students (prompt test case).
- ✅ Subjects with no conflicts remain isolated vertices.
- ✅ Isolated vertices handling and empty graph safety.
- ✅ Graph symmetry and strict self-loop prevention.
- ✅ Correct edge count calculations.
- ✅ Duplicate registrations prevented.
- ✅ Invalid student/subject registration foreign keys rejected.
- ✅ Correct Greedy colouring.
- ✅ Correct Welsh–Powell colouring (degree sorting and ID tie-breaking).
- ✅ Correct DSATUR colouring (saturation degree tracking).
- ✅ Known chromatic numbers:
  - Complete graph $K_5 \implies \chi(K_5) = 5$
  - Even cycle $C_4 \implies \chi(C_4) = 2$
  - Odd cycle $C_5 \implies \chi(C_5) = 3$
- ✅ No adjacent vertices receiving the same colour.
- ✅ Multi-objective workload optimizer chromatic number preservation.
- ✅ Population statistics calculations (mean, population variance, standard deviation).
- ✅ Consecutive examination days detection for students.
- ✅ Production timetable: strictly 1 exam per day, no duplicates, no exam before start date.
- ✅ Timetable CSV export formatting.
- ✅ Persistence of records across SQLite restarts and connections.

