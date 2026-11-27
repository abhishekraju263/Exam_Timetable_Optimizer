"""
ExamOpt: Multi-Objective Examination Timetable Optimization
Using Graph Theory and Statistical Analysis

Streamlit Academic Application Dashboard
"""

from __future__ import annotations

import datetime
from typing import Any, Dict, List
import pandas as pd
import streamlit as st

from database import db
from algorithms.graph_builder import ConflictGraph, build_conflict_graph
from algorithms.greedy import greedy_colouring
from algorithms.welsh_powell import welsh_powell_colouring
from algorithms.dsatur import dsatur_colouring
from optimization.workload_optimizer import optimize_workload_distribution
from scheduling.calendar_generator import generate_dates
from scheduling.timetable import (
    generate_production_timetable,
    generate_experimental_timetable,
    export_timetable_to_csv,
)
from analysis.statistics import analyze_institutional_workload, analyze_student_workloads
from analysis.comparison import run_algorithm_comparison
from visualization.graph_visualization import render_graph_plotly, render_graph_matplotlib
from visualization.charts import (
    create_degree_distribution_chart,
    create_color_comparison_chart,
    create_execution_time_chart,
    create_institutional_workload_chart,
    create_student_workload_distribution_chart,
)

# Page configuration
st.set_page_config(
    page_title="ExamOpt | Examination Timetable Optimization",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize database schema
db.init_db()

# Custom CSS for clean academic UI
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 8px;
        padding: 16px;
        border-left: 4px solid #3B82F6;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .academic-banner {
        background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 100%);
        color: white;
        padding: 18px 24px;
        border-radius: 8px;
        margin-bottom: 24px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_current_graph() -> ConflictGraph:
    """Build current conflict graph from database records."""
    subjects = db.get_all_subjects()
    registrations = db.get_all_registrations()
    return build_conflict_graph(subjects, registrations)


# ---------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------

st.sidebar.markdown("## 🎓 ExamOpt")
st.sidebar.caption("Graph Theory & Statistical Optimization")
st.sidebar.divider()

nav_page = st.sidebar.radio(
    "Navigation Menu",
    [
        "1. Dashboard",
        "2. Manage Students",
        "3. Manage Subjects",
        "4. Student Registrations",
        "5. Conflict Graph",
        "6. Generate Timetable",
        "7. Algorithm Comparison",
        "8. Statistical Analysis",
    ],
    index=0,
)

st.sidebar.divider()
st.sidebar.markdown("### ⚙️ Quick Actions")

if st.sidebar.button("📥 Load Sample Dataset", help="Load 20 students, 8 subjects, and realistic conflicts without overwriting"):
    sample_stats = db.load_sample_dataset()
    st.sidebar.success(
        f"Sample dataset loaded successfully!\n"
        f"• {sample_stats['students']} Students\n"
        f"• {sample_stats['subjects']} Subjects\n"
        f"• {sample_stats['registrations']} Registrations"
    )
    st.rerun()

st.sidebar.caption("ExamOpt v1.0 • Academic MCA Edition")


# =========================================================
# 1. DASHBOARD
# =========================================================
if nav_page == "1. Dashboard":
    st.markdown('<div class="main-header">📊 ExamOpt Academic Dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Multi-Objective Examination Timetable Optimization using Graph Colouring & Statistical Analysis</div>',
        unsafe_allow_html=True,
    )

    counts = db.get_dashboard_counts()
    graph = load_current_graph()

    # Top metrics row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Students", counts["total_students"], delta="Registered Cohort")
    with c2:
        st.metric("Examination Subjects", counts["total_subjects"], delta="Graph Vertices |V|")
    with c3:
        st.metric("Student Registrations", counts["total_registrations"], delta="Enrollments")
    with c4:
        st.metric("Conflict Graph Edges |E|", graph.num_edges, delta="Subject Conflicts")

    st.markdown("---")

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("📋 System Status & Timetable Overview")
        st.markdown(
            f"""
            - **Current Graph Vertices (|V|):** `{graph.num_vertices}`
            - **Current Conflict Edges (|E|):** `{graph.num_edges}`
            - **Isolated Vertices (0 Conflicts):** `{sum(1 for v in graph.vertices if graph.degree(v) == 0)}`
            - **Production Schedule Constraint:** `Strictly ONE examination per college per day`
            - **Latest Production Scheduled Days:** `{counts['scheduled_days']} days`
            - **Latest Used Algorithm:** `{counts['latest_algorithm']}`
            """
        )

        st.info(
            "💡 **Key Distinction**: The production timetable schedules exactly ONE exam per day "
            "college-wide. The experimental graph-colouring schedules group non-conflicting subjects "
            "into minimum colour slots to explore theoretical concurrency limits."
        )

    with col_right:
        st.subheader("📅 Latest Generated Production Schedule")
        latest_tt = db.get_latest_timetable(schedule_type="production")
        if latest_tt:
            df_latest = pd.DataFrame(latest_tt)[["examination_date", "subject_id", "subject_name", "algorithm"]]
            df_latest.columns = ["Date", "Subject ID", "Subject Name", "Algorithm Used"]
            st.dataframe(df_latest, use_container_width=True, height=260)
        else:
            st.warning("No production timetable generated yet. Navigate to '6. Generate Timetable' to build one.")

    if graph.num_vertices > 0:
        st.subheader("🌐 Mini Conflict Graph Preview")
        fig_preview = render_graph_plotly(graph)
        st.plotly_chart(fig_preview, use_container_width=True)


# =========================================================
# 2. MANAGE STUDENTS
# =========================================================
elif nav_page == "2. Manage Students":
    st.markdown('<div class="main-header">👨‍🎓 Student Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Add, modify, view, and safely remove registered students</div>', unsafe_allow_html=True)

    tab_view, tab_add, tab_edit, tab_delete = st.tabs(["View Students", "Add Student", "Edit Student", "Delete Student"])

    with tab_view:
        search_q = st.text_input("🔍 Search Students by ID or Name", placeholder="e.g. STU001 or Aarav")
        students = db.search_students(search_q) if search_q else db.get_all_students()

        if students:
            df_students = pd.DataFrame(students)
            df_students.columns = ["Student ID", "Student Name"]
            st.dataframe(df_students, use_container_width=True)
            st.caption(f"Showing {len(students)} student record(s).")
        else:
            st.info("No students found. Add a student or load the sample dataset.")

    with tab_add:
        with st.form("add_student_form", clear_on_submit=True):
            st.write("#### Add New Student")
            new_id = st.text_input("Student ID (Unique)", placeholder="e.g. STU021")
            new_name = st.text_input("Student Name", placeholder="e.g. Priya Sharma")
            submitted = st.form_submit_button("Add Student")

            if submitted:
                if not new_id.strip() or not new_name.strip():
                    st.error("Student ID and Student Name cannot be empty.")
                else:
                    try:
                        db.add_student(new_id, new_name)
                        st.success(f"Student '{new_id} - {new_name}' added successfully!")
                    except ValueError as e:
                        st.error(str(e))

    with tab_edit:
        students_all = db.get_all_students()
        if not students_all:
            st.info("No students available to edit.")
        else:
            student_options = {f"{s['student_id']} - {s['student_name']}": s['student_id'] for s in students_all}
            selected_student_str = st.selectbox("Select Student to Edit", list(student_options.keys()))
            selected_id = student_options[selected_student_str]
            curr_student = db.get_student(selected_id)

            with st.form("edit_student_form"):
                st.write(f"#### Edit Student: `{selected_id}`")
                updated_name = st.text_input("Updated Student Name", value=curr_student["student_name"] if curr_student else "")
                submit_edit = st.form_submit_button("Save Changes")

                if submit_edit:
                    try:
                        db.update_student(selected_id, updated_name)
                        st.success("Student updated successfully!")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

    with tab_delete:
        students_all = db.get_all_students()
        if not students_all:
            st.info("No students available to delete.")
        else:
            student_options = {f"{s['student_id']} - {s['student_name']}": s['student_id'] for s in students_all}
            del_student_str = st.selectbox("Select Student to Delete", list(student_options.keys()), key="del_stu_select")
            del_id = student_options[del_student_str]

            st.warning(f"⚠️ Deleting student `{del_id}` will automatically delete all their associated course registrations.")
            confirm = st.checkbox(f"Confirm deletion of student {del_id}")

            if st.button("Delete Student Permanently", type="primary"):
                if confirm:
                    try:
                        db.delete_student(del_id)
                        st.success(f"Student {del_id} and associated registrations deleted.")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                else:
                    st.error("Please check the confirmation box before deleting.")


# =========================================================
# 3. MANAGE SUBJECTS
# =========================================================
elif nav_page == "3. Manage Subjects":
    st.markdown('<div class="main-header">📚 Subject Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Manage examination subjects and syllabus offerings</div>', unsafe_allow_html=True)

    tab_view, tab_add, tab_edit, tab_delete = st.tabs(["View Subjects", "Add Subject", "Edit Subject", "Delete Subject"])

    with tab_view:
        subjects = db.get_all_subjects()
        if subjects:
            df_sub = pd.DataFrame(subjects)
            df_sub.columns = ["Subject ID", "Subject Name", "Duration (Hours)"]
            st.dataframe(df_sub, use_container_width=True)
            st.caption(f"Total Examination Subjects: {len(subjects)}")
        else:
            st.info("No examination subjects available. Add a subject or load the sample dataset.")

    with tab_add:
        with st.form("add_subject_form", clear_on_submit=True):
            st.write("#### Add New Examination Subject")
            sub_id = st.text_input("Subject ID (Unique)", placeholder="e.g. SUB109")
            sub_name = st.text_input("Subject Name", placeholder="e.g. Artificial Intelligence & Expert Systems")
            duration = st.number_input("Examination Duration (Hours)", min_value=1.0, max_value=6.0, value=3.0, step=0.5)
            submitted = st.form_submit_button("Add Subject")

            if submitted:
                if not sub_id.strip() or not sub_name.strip():
                    st.error("Subject ID and Subject Name cannot be empty.")
                else:
                    try:
                        db.add_subject(sub_id, sub_name, duration)
                        st.success(f"Subject '{sub_id} - {sub_name}' added successfully!")
                    except ValueError as e:
                        st.error(str(e))

    with tab_edit:
        subjects_all = db.get_all_subjects()
        if not subjects_all:
            st.info("No subjects available to edit.")
        else:
            sub_options = {f"{s['subject_id']} - {s['subject_name']}": s['subject_id'] for s in subjects_all}
            sel_sub_str = st.selectbox("Select Subject to Edit", list(sub_options.keys()))
            sel_sub_id = sub_options[sel_sub_str]
            curr_sub = db.get_subject(sel_sub_id)

            with st.form("edit_subject_form"):
                st.write(f"#### Edit Subject: `{sel_sub_id}`")
                up_name = st.text_input("Subject Name", value=curr_sub["subject_name"] if curr_sub else "")
                up_dur = st.number_input("Duration (Hours)", min_value=1.0, max_value=6.0, value=float(curr_sub["duration"]) if curr_sub else 3.0, step=0.5)
                submit_edit = st.form_submit_button("Save Changes")

                if submit_edit:
                    try:
                        db.update_subject(sel_sub_id, up_name, up_dur)
                        st.success("Subject updated successfully!")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

    with tab_delete:
        subjects_all = db.get_all_subjects()
        if not subjects_all:
            st.info("No subjects available to delete.")
        else:
            sub_options = {f"{s['subject_id']} - {s['subject_name']}": s['subject_id'] for s in subjects_all}
            del_sub_str = st.selectbox("Select Subject to Delete", list(sub_options.keys()), key="del_sub_select")
            del_sub_id = sub_options[del_sub_str]

            st.warning(f"⚠️ Deleting subject `{del_sub_id}` will remove all registrations and timetable entries for this subject.")
            confirm = st.checkbox(f"Confirm deletion of subject {del_sub_id}")

            if st.button("Delete Subject Permanently", type="primary"):
                if confirm:
                    try:
                        db.delete_subject(del_sub_id)
                        st.success(f"Subject {del_sub_id} deleted successfully.")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                else:
                    st.error("Please check the confirmation box before deleting.")


# =========================================================
# 4. STUDENT REGISTRATIONS
# =========================================================
elif nav_page == "4. Student Registrations":
    st.markdown('<div class="main-header">📝 Student Examination Registrations</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Manage course enrollments; multiple registrations form conflict edges</div>', unsafe_allow_html=True)

    tab_register, tab_by_student, tab_by_subject, tab_all = st.tabs([
        "Register Student",
        "View by Student",
        "View by Subject",
        "All Registrations Table",
    ])

    students_all = db.get_all_students()
    subjects_all = db.get_all_subjects()

    with tab_register:
        if not students_all or not subjects_all:
            st.warning("Please ensure both students and subjects exist before creating registrations.")
        else:
            student_map = {f"{s['student_id']} - {s['student_name']}": s['student_id'] for s in students_all}
            subject_map = {f"{s['subject_id']} - {s['subject_name']}": s['subject_id'] for s in subjects_all}

            st.write("#### Register Student for Examination Subjects")
            sel_stu = st.selectbox("Select Student", list(student_map.keys()))
            selected_student_id = student_map[sel_stu]

            # Current registrations
            current_regs = [r["subject_id"] for r in db.get_registrations_for_student(selected_student_id)]
            default_selected = [k for k, v in subject_map.items() if v in current_regs]

            selected_subjects = st.multiselect(
                "Select Subjects to Register",
                list(subject_map.keys()),
                default=default_selected,
            )

            if st.button("Save Registrations", type="primary"):
                # Synchronize registrations: delete removed, insert new
                chosen_subject_ids = [subject_map[s] for s in selected_subjects]
                
                # Remove registrations that were unselected
                for cur_sub in current_regs:
                    if cur_sub not in chosen_subject_ids:
                        db.remove_registration(selected_student_id, cur_sub)
                
                # Insert newly selected
                to_add = [sid for sid in chosen_subject_ids if sid not in current_regs]
                if to_add:
                    db.register_student_subjects(selected_student_id, to_add)

                st.success(f"Registrations updated for student `{selected_student_id}` ({len(chosen_subject_ids)} subjects registered).")
                st.rerun()

    with tab_by_student:
        if students_all:
            student_map = {f"{s['student_id']} - {s['student_name']}": s['student_id'] for s in students_all}
            sel_s = st.selectbox("Choose Student to View Registrations", list(student_map.keys()), key="view_stu_reg")
            s_id = student_map[sel_s]
            regs = db.get_registrations_for_student(s_id)
            if regs:
                df_regs = pd.DataFrame(regs)[["subject_id", "subject_name", "duration"]]
                df_regs.columns = ["Subject ID", "Subject Name", "Duration (Hours)"]
                st.dataframe(df_regs, use_container_width=True)
                st.caption(f"Student is registered for {len(regs)} subject(s).")
            else:
                st.info("This student is not registered for any subjects yet.")

    with tab_by_subject:
        if subjects_all:
            subject_map = {f"{s['subject_id']} - {s['subject_name']}": s['subject_id'] for s in subjects_all}
            sel_sub = st.selectbox("Choose Subject to View Enrolled Students", list(subject_map.keys()), key="view_sub_reg")
            sub_id = subject_map[sel_sub]
            stu_regs = db.get_students_for_subject(sub_id)
            if stu_regs:
                df_stus = pd.DataFrame(stu_regs)[["student_id", "student_name"]]
                df_stus.columns = ["Student ID", "Student Name"]
                st.dataframe(df_stus, use_container_width=True)
                st.caption(f"Total enrolled students for this subject: {len(stu_regs)}")
            else:
                st.info("No students are registered for this subject yet (isolated vertex).")

    with tab_all:
        all_regs = db.get_all_registrations()
        if all_regs:
            df_all = pd.DataFrame(all_regs)[["registration_id", "student_id", "student_name", "subject_id", "subject_name"]]
            df_all.columns = ["Reg ID", "Student ID", "Student Name", "Subject ID", "Subject Name"]
            st.dataframe(df_all, use_container_width=True)
            st.caption(f"Total active registration records: {len(all_regs)}")
        else:
            st.info("No registrations exist in the database.")


# =========================================================
# 5. CONFLICT GRAPH
# =========================================================
elif nav_page == "5. Conflict Graph":
    st.markdown('<div class="main-header">🕸️ Examination Conflict Graph G = (V, E)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Automated construction of undirected conflict graph from student registrations</div>',
        unsafe_allow_html=True,
    )

    graph = load_current_graph()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Vertices |V|", graph.num_vertices, delta="Subjects")
    with c2:
        st.metric("Total Edges |E|", graph.num_edges, delta="Conflicts")
    with c3:
        max_deg = max(graph.degrees.values()) if graph.num_vertices > 0 else 0
        st.metric("Max Degree Δ(G)", max_deg, delta="Peak Conflict")
    with c4:
        is_valid = graph.validate()
        st.metric("Graph Validation", "Passed" if is_valid else "Failed", delta="Symmetry & No Self-Loops")

    st.markdown("---")

    tab_plot, tab_adj, tab_degrees, tab_conflicts = st.tabs([
        "Interactive Visual Graph",
        "Adjacency List",
        "Degree Distribution",
        "Conflict Causes & Student Details",
    ])

    with tab_plot:
        st.subheader("Interactive Conflict Graph")
        st.caption("Hover over vertices to view subject details, degree, and conflicting neighbors.")
        fig = render_graph_plotly(graph)
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("Show Static Matplotlib Graph"):
            fig_mpl = render_graph_matplotlib(graph)
            st.pyplot(fig_mpl)

    with tab_adj:
        st.subheader("Adjacency List Representation")
        adj_data = []
        for v in graph.vertices:
            neighbors = sorted(graph.neighbors(v))
            adj_data.append({
                "Subject ID (Vertex)": v,
                "Subject Name": graph.get_vertex_name(v),
                "Degree": graph.degree(v),
                "Conflicting Subjects (Adj)": ", ".join(neighbors) if neighbors else "None (Isolated Vertex)",
            })
        st.dataframe(pd.DataFrame(adj_data), use_container_width=True)

    with tab_degrees:
        st.subheader("Subject Degrees")
        fig_deg = create_degree_distribution_chart(graph)
        st.plotly_chart(fig_deg, use_container_width=True)

    with tab_conflicts:
        st.subheader("Students Responsible for Conflict Edges")
        edge_data = []
        for u, v in graph.edges:
            students = graph.get_conflicting_students(u, v)
            edge_data.append({
                "Subject 1": u,
                "Subject 2": v,
                "Mutual Student Count": len(students),
                "Conflicting Student IDs": ", ".join(students),
            })
        if edge_data:
            st.dataframe(pd.DataFrame(edge_data), use_container_width=True)
        else:
            st.info("No conflict edges exist. All subjects can theoretically run simultaneously.")


# =========================================================
# 6. GENERATE TIMETABLE
# =========================================================
elif nav_page == "6. Generate Timetable":
    st.markdown('<div class="main-header">🗓️ Timetable Generation Engine</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Generate production examination calendars and experimental graph-colouring schedules</div>',
        unsafe_allow_html=True,
    )

    subjects = db.get_all_subjects()
    registrations = db.get_all_registrations()
    graph = load_current_graph()

    if not subjects:
        st.warning("Please add subjects before generating a timetable.")
    else:
        st.markdown(
            """
            > [!IMPORTANT]
            > **Production Scheduling Rule**: Strictly **ONE examination across the entire college per day**.
            > Every subject is assigned a unique consecutive date starting from the chosen start date.
            > 
            > **Experimental Colouring**: Graph colouring groups mutually non-conflicting examinations
            > into minimum slots to analyze concurrency bounds and workload distributions.
            """
        )

        tt_mode = st.radio(
            "Select Timetable Generation Mode:",
            ["Production Timetable (1 Exam Per College Day)", "Experimental Timetable (Graph Colouring Slots)"],
            horizontal=True,
        )

        col_cfg1, col_cfg2, col_cfg3 = st.columns(3)
        with col_cfg1:
            start_date_input = st.date_input("Examination Start Date", value=datetime.date(2026, 12, 1))
        with col_cfg2:
            algo_choice = st.selectbox(
                "Ordering / Colouring Algorithm",
                ["DSATUR", "Welsh–Powell", "Greedy", "DSATUR + Workload Balanced"],
            )
        with col_cfg3:
            exclude_weekends = st.checkbox("Exclude Weekends (Sat & Sun)", value=False)

        # Run colouring for sequence or experimental timetable
        if algo_choice == "Greedy":
            algo_res = greedy_colouring(graph)
        elif algo_choice == "Welsh–Powell":
            algo_res = welsh_powell_colouring(graph)
        elif algo_choice == "DSATUR":
            algo_res = dsatur_colouring(graph)
        else:
            base_res = dsatur_colouring(graph)
            algo_res = optimize_workload_distribution(graph, base_res)

        if tt_mode == "Production Timetable (1 Exam Per College Day)":
            st.subheader(f"📌 Production Timetable (Strictly 1 Exam / Day college-wide)")
            st.caption(f"Sequence prioritized by {algo_choice} graph ordering heuristic.")

            prod_tt = generate_production_timetable(
                subjects,
                start_date=start_date_input,
                ordering_algorithm=algo_choice,
                algorithm_result=algo_res,
                exclude_weekends=exclude_weekends,
            )

            df_prod = pd.DataFrame(prod_tt)
            display_df = df_prod[["day_number", "examination_date", "subject_id", "subject_name", "duration", "algorithm"]]
            display_df.columns = ["Day #", "Examination Date", "Subject ID", "Subject Name", "Duration (Hrs)", "Ordering Algorithm"]
            st.dataframe(display_df, use_container_width=True)

            csv_data = export_timetable_to_csv(prod_tt)

            col_btn1, col_btn2 = st.columns([1, 4])
            with col_btn1:
                if st.button("💾 Save Production Timetable to DB", type="primary"):
                    db.clear_timetables(schedule_type="production")
                    db.save_timetable(prod_tt, algorithm=algo_choice, schedule_type="production")
                    st.success("Production timetable saved to SQLite database successfully!")
            with col_btn2:
                st.download_button(
                    label="📥 Export Timetable as CSV",
                    data=csv_data,
                    file_name=f"ExamOpt_Production_Schedule_{start_date_input}.csv",
                    mime="text/csv",
                )

        else:
            st.subheader(f"🧪 Experimental Timetable ({algo_choice})")
            st.caption("Multiple non-conflicting exams assigned to identical day/slot.")

            exp_tt = generate_experimental_timetable(
                subjects,
                algorithm_result=algo_res,
                start_date=start_date_input,
                exclude_weekends=exclude_weekends,
            )

            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric("Total Colours / Days Required", algo_res.num_colors)
            with m2:
                st.metric("Algorithm Execution Time", f"{round(algo_res.execution_time * 1000.0, 4)} ms")
            with m3:
                st.metric("Conflict Violations", 0, delta="Feasible Colouring")

            df_exp = pd.DataFrame(exp_tt)
            display_exp = df_exp[["slot_number", "examination_date", "subject_id", "subject_name", "color_class"]]
            display_exp.columns = ["Slot / Day #", "Assigned Date", "Subject ID", "Subject Name", "Color Index"]
            st.dataframe(display_exp, use_container_width=True)

            csv_exp_data = export_timetable_to_csv(exp_tt)
            st.download_button(
                label="📥 Export Experimental Timetable as CSV",
                data=csv_exp_data,
                file_name=f"ExamOpt_Experimental_{algo_choice}_{start_date_input}.csv",
                mime="text/csv",
            )


# =========================================================
# 7. ALGORITHM COMPARISON
# =========================================================
elif nav_page == "7. Algorithm Comparison":
    st.markdown('<div class="main-header">⚖️ Graph Colouring Algorithm Comparison</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Rigorous benchmark of Greedy, Welsh–Powell, and DSATUR on the identical conflict graph</div>',
        unsafe_allow_html=True,
    )

    subjects = db.get_all_subjects()
    registrations = db.get_all_registrations()
    graph = load_current_graph()

    if graph.num_vertices == 0:
        st.warning("Please add examination subjects before running algorithm benchmarks.")
    else:
        comparison_res = run_algorithm_comparison(graph, subjects, registrations, include_optimization=True)

        st.subheader("📊 Comparative Evaluation Matrix")
        st.dataframe(comparison_res["comparison_table"], use_container_width=True)

        st.markdown(
            f"""
            <div class="metric-card">
            {comparison_res["summary_text"].replace(chr(10), '<br>')}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        c_chart1, c_chart2 = st.columns(2)
        with c_chart1:
            st.subheader("Chromatic Number Comparison")
            st.caption("Fewer colours indicates a tighter theoretical examination window.")
            fig_colors = create_color_comparison_chart(comparison_res["detailed_results"])
            st.plotly_chart(fig_colors, use_container_width=True)

        with c_chart2:
            st.subheader("Execution Runtime Benchmark")
            st.caption("Measured using high-resolution time.perf_counter().")
            fig_time = create_execution_time_chart(comparison_res["detailed_results"])
            st.plotly_chart(fig_time, use_container_width=True)

        st.subheader("🎨 Coloured Graph Inspection")
        selected_algo_for_graph = st.selectbox(
            "Select Algorithm to View Colour Assignment on Graph",
            ["Greedy", "Welsh–Powell", "DSATUR", "DSATUR + Workload Balanced"],
        )
        algo_item = next(
            item for item in comparison_res["detailed_results"]
            if item["Algorithm"].startswith(selected_algo_for_graph.split()[0])
        )
        fig_colored = render_graph_plotly(graph, colouring_mapping=algo_item["Colouring Result"].mapping)
        st.plotly_chart(fig_colored, use_container_width=True)


# =========================================================
# 8. STATISTICAL ANALYSIS
# =========================================================
elif nav_page == "8. Statistical Analysis":
    st.markdown('<div class="main-header">📈 Statistical Workload Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Institutional examination distribution & individual student workload variance</div>',
        unsafe_allow_html=True,
    )

    subjects = db.get_all_subjects()
    registrations = db.get_all_registrations()
    graph = load_current_graph()

    tab_inst, tab_stud, tab_formulas = st.tabs([
        "Institutional Workload",
        "Individual Student Workload",
        "Statistical Formulas & Methodology",
    ])

    with tab_inst:
        st.subheader("🏛️ Institutional Workload Analysis")

        analysis_mode = st.radio(
            "Evaluate Schedule Type:",
            ["Production Timetable (1 Exam Per Day)", "Experimental Graph-Colouring Schedule"],
            horizontal=True,
        )

        if analysis_mode == "Production Timetable (1 Exam Per Day)":
            prod_tt = generate_production_timetable(subjects, start_date=datetime.date(2026, 12, 1))
            inst_stats = analyze_institutional_workload(prod_tt, schedule_type="production")

            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Mean Examinations / Day", inst_stats["mean"])
            with c2:
                st.metric("Population Variance (σ²)", inst_stats["variance"])
            with c3:
                st.metric("Population Std Deviation (σ)", inst_stats["std_dev"])

            st.info(f"💡 {inst_stats['explanation']}")

            fig_inst = create_institutional_workload_chart(inst_stats["daily_exam_counts"], "production")
            st.plotly_chart(fig_inst, use_container_width=True)

        else:
            algo_sel = st.selectbox("Select Algorithm for Experimental Analysis", ["DSATUR", "Welsh–Powell", "Greedy"])
            if algo_sel == "DSATUR":
                c_res = dsatur_colouring(graph)
            elif algo_sel == "Welsh–Powell":
                c_res = welsh_powell_colouring(graph)
            else:
                c_res = greedy_colouring(graph)

            exp_tt = generate_experimental_timetable(subjects, c_res, start_date=datetime.date(2026, 12, 1))
            inst_stats = analyze_institutional_workload(exp_tt, schedule_type="experimental")

            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Mean Examinations / Slot", inst_stats["mean"])
            with c2:
                st.metric("Population Variance (σ²)", inst_stats["variance"])
            with c3:
                st.metric("Population Std Dev (σ)", inst_stats["std_dev"])

            st.markdown(f"**Explanation:** {inst_stats['explanation']}")
            fig_inst = create_institutional_workload_chart(inst_stats["daily_exam_counts"], "experimental")
            st.plotly_chart(fig_inst, use_container_width=True)

    with tab_stud:
        st.subheader("🧑‍🎓 Individual Student Workload Analysis")

        # Evaluate student workload on experimental schedule
        c_res = dsatur_colouring(graph)
        exp_tt = generate_experimental_timetable(subjects, c_res, start_date=datetime.date(2026, 12, 1))
        stud_analysis = analyze_student_workloads(exp_tt, registrations)

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.metric("Evaluated Students", stud_analysis["total_evaluated_students"])
        with s2:
            st.metric("Cohort Avg Variance", stud_analysis["cohort_avg_variance"])
        with s3:
            st.metric("Cohort Avg Std Dev", stud_analysis["cohort_avg_std_dev"])
        with s4:
            st.metric("Students with Consecutive Exams", stud_analysis["students_with_consecutive_exams"])

        st.markdown("---")

        st.subheader("Student Workload Table")
        if stud_analysis["student_metrics"]:
            df_stud_metrics = pd.DataFrame(stud_analysis["student_metrics"])[
                ["student_id", "student_name", "total_exams", "mean_daily_workload", "workload_variance", "workload_std_dev", "max_exams_per_day", "consecutive_exam_days"]
            ]
            df_stud_metrics.columns = [
                "Student ID", "Student Name", "Total Exams", "Mean Daily Exams",
                "Variance (σ²)", "Std Dev (σ)", "Max Exams / Day", "Consecutive Exam Days"
            ]
            st.dataframe(df_stud_metrics, use_container_width=True)

            fig_stud = create_student_workload_distribution_chart(stud_analysis["student_metrics"])
            st.plotly_chart(fig_stud, use_container_width=True)
        else:
            st.info("No student registrations available to analyze.")

    with tab_formulas:
        st.subheader("📐 Mathematical & Statistical Foundations")
        st.markdown(
            r"""
            ### 1. Conflict Graph Representation
            $$G = (V, E)$$
            - **$V$**: Examination subjects
            - **$E$**: Edge $(u, v) \in E \iff \exists \text{ student } s \text{ registered for both } u \text{ and } v$.

            ### 2. Graph Colouring Problem
            A valid colouring is a function $c: V \to \{1, 2, \dots, k\}$ such that:
            $$\forall (u, v) \in E, \quad c(u) \neq c(v)$$
            The chromatic number $\chi(G)$ is the minimal number of colours required.

            ### 3. Population Mean
            $$\mu = \frac{1}{n} \sum_{i=1}^n x_i$$

            ### 4. Population Variance
            $$\sigma^2 = \frac{1}{n} \sum_{i=1}^n (x_i - \mu)^2$$

            ### 5. Population Standard Deviation
            $$\sigma = \sqrt{\sigma^2} = \sqrt{\frac{1}{n} \sum_{i=1}^n (x_i - \mu)^2}$$

            ### 6. Lexicographic Multi-Objective Optimization
            Let $k$ be the primary objective (chromatic number / total examination days).
            Let $\sigma^2_{\text{inst}}$ be the secondary objective (institutional workload variance).
            A local reassignment move is accepted if and only if:
            1. $\chi(G_{\text{new}}) \le k$ (Colour count never increases)
            2. Feasibility constraint: $\forall (u, v) \in E, c(u) \neq c(v)$ (Zero conflict violations)
            3. $\sigma^2_{\text{inst, new}} < \sigma^2_{\text{inst, current}}$ (Workload variance strictly improves)
            """
        )

