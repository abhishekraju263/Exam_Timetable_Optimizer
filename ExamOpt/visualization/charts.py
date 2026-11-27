"""
ExamOpt Statistical and Algorithm Visual Charts Module
Provides Plotly interactive chart builders for degree distribution,
algorithm comparisons, institutional workloads, and student distributions.
"""

from __future__ import annotations

from typing import Any, Dict, List
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from algorithms.graph_builder import ConflictGraph


def create_degree_distribution_chart(graph: ConflictGraph) -> go.Figure:
    """
    Bar chart showing vertex degree (number of conflicting courses) for each subject.
    """
    degrees = graph.degrees
    df = pd.DataFrame([
        {"Subject ID": sid, "Degree": deg, "Subject Name": graph.get_vertex_name(sid)}
        for sid, deg in degrees.items()
    ])
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No subjects available", showarrow=False)
        return fig

    df = df.sort_values(by="Degree", ascending=False)
    fig = px.bar(
        df,
        x="Subject ID",
        y="Degree",
        hover_data=["Subject Name"],
        title="Subject Degree (Number of Conflicts per Subject)",
        color="Degree",
        color_continuous_scale="Viridis",
    )
    fig.update_layout(
        xaxis_title="Subject ID",
        yaxis_title="Degree (Number of Conflicting Subjects)",
        plot_bgcolor="#F8FAFC",
        margin=dict(l=40, r=40, t=50, b=40),
    )
    return fig


def create_color_comparison_chart(comparison_data: List[Dict[str, Any]]) -> go.Figure:
    """
    Bar chart comparing chromatic number (number of colours / examination days)
    across colouring algorithms.
    """
    df = pd.DataFrame([
        {
            "Algorithm": item["Algorithm"],
            "Number of Colours": item["Number of Colours"],
        }
        for item in comparison_data
    ])

    fig = px.bar(
        df,
        x="Algorithm",
        y="Number of Colours",
        text="Number of Colours",
        title="Comparison of Examination Days (Number of Colours Required)",
        color="Algorithm",
        color_discrete_sequence=["#2B6CB0", "#319795", "#805AD5", "#DD6B20"],
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        yaxis_title="Number of Colours (Slots/Days)",
        showlegend=False,
        plot_bgcolor="#F8FAFC",
        margin=dict(l=40, r=40, t=50, b=40),
    )
    return fig


def create_execution_time_chart(comparison_data: List[Dict[str, Any]]) -> go.Figure:
    """
    Bar chart comparing execution time in milliseconds across algorithms.
    """
    df = pd.DataFrame([
        {
            "Algorithm": item["Algorithm"],
            "Execution Time (ms)": item["Execution Time (ms)"],
        }
        for item in comparison_data
    ])

    fig = px.bar(
        df,
        x="Algorithm",
        y="Execution Time (ms)",
        text="Execution Time (ms)",
        title="Algorithm Execution Time (Milliseconds)",
        color="Algorithm",
        color_discrete_sequence=["#38A169", "#D69E2E", "#E53E3E", "#3182CE"],
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        yaxis_title="Time (ms)",
        showlegend=False,
        plot_bgcolor="#F8FAFC",
        margin=dict(l=40, r=40, t=50, b=40),
    )
    return fig


def create_institutional_workload_chart(daily_counts: Dict[str, int], schedule_type: str) -> go.Figure:
    """
    Bar chart displaying number of examinations scheduled per date/slot.
    """
    df = pd.DataFrame([
        {"Examination Date / Slot": str(day), "Examinations": count}
        for day, count in daily_counts.items()
    ])
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No scheduled dates available", showarrow=False)
        return fig

    title = (
        f"Institutional Workload: Examinations Scheduled Per Day ({schedule_type.capitalize()} Schedule)"
    )
    fig = px.bar(
        df,
        x="Examination Date / Slot",
        y="Examinations",
        text="Examinations",
        title=title,
        color="Examinations",
        color_continuous_scale="Blues",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        xaxis_title="Examination Date / Slot",
        yaxis_title="Number of Examinations",
        plot_bgcolor="#F8FAFC",
        margin=dict(l=40, r=40, t=50, b=40),
    )
    return fig


def create_student_workload_distribution_chart(student_metrics: List[Dict[str, Any]]) -> go.Figure:
    """
    Histogram and Box Plot displaying distribution of student total exams and workload variances.
    """
    if not student_metrics:
        fig = go.Figure()
        fig.add_annotation(text="No student workload data available", showarrow=False)
        return fig

    df = pd.DataFrame(student_metrics)

    fig = px.histogram(
        df,
        x="total_exams",
        nbins=10,
        title="Distribution of Total Registered Examinations per Student",
        labels={"total_exams": "Number of Registered Examinations"},
        color_discrete_sequence=["#4299E1"],
    )
    fig.update_layout(
        xaxis_title="Registered Examinations per Student",
        yaxis_title="Student Count",
        plot_bgcolor="#F8FAFC",
        margin=dict(l=40, r=40, t=50, b=40),
    )
    return fig

