"""
ExamOpt Conflict Graph Visualization Module
Generates Matplotlib and interactive Plotly figures for the examination conflict graph.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import matplotlib.pyplot as plt
import networkx as nx
import plotly.graph_objects as go

from algorithms.graph_builder import ConflictGraph

PALETTE = [
    "#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F",
    "#EDC948", "#B07AA1", "#FF9DA7", "#9C755F", "#BAB0AC",
    "#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD",
]


def render_graph_matplotlib(
    graph: ConflictGraph,
    colouring_mapping: Optional[Dict[str, int]] = None,
    figsize: tuple = (10, 7),
) -> plt.Figure:
    """
    Render static conflict graph using Matplotlib and NetworkX.
    Vertices are coloured by algorithm colour class if mapping is provided.
    """
    nx_graph = graph.to_networkx()
    fig, ax = plt.subplots(figsize=figsize)

    if graph.num_vertices == 0:
        ax.text(0.5, 0.5, "Empty Graph (No Vertices)", horizontalalignment="center", verticalalignment="center")
        ax.axis("off")
        return fig

    # Layout calculation: Kamada-Kawai or spring
    try:
        pos = nx.spring_layout(nx_graph, seed=42, k=1.0 / (graph.num_vertices ** 0.5 if graph.num_vertices > 0 else 1))
    except Exception:
        pos = nx.circular_layout(nx_graph)

    # Node colors
    if colouring_mapping:
        node_colors = [
            PALETTE[colouring_mapping.get(n, 0) % len(PALETTE)]
            for n in nx_graph.nodes()
        ]
    else:
        node_colors = ["#4E79A7"] * len(nx_graph.nodes())

    # Draw edges
    nx.draw_networkx_edges(
        nx_graph,
        pos,
        ax=ax,
        edge_color="#A0AEC0",
        alpha=0.7,
        width=1.5,
    )

    # Draw nodes
    nx.draw_networkx_nodes(
        nx_graph,
        pos,
        ax=ax,
        node_color=node_colors,
        node_size=850,
        edgecolors="#2D3748",
        linewidths=1.5,
    )

    # Draw node labels
    labels = {n: f"{n}\n(d={graph.degree(n)})" for n in nx_graph.nodes()}
    nx.draw_networkx_labels(
        nx_graph,
        pos,
        labels=labels,
        ax=ax,
        font_size=8,
        font_weight="bold",
        font_family="sans-serif",
    )

    title = f"Conflict Graph G = (V, E) | |V|={graph.num_vertices}, |E|={graph.num_edges}"
    if colouring_mapping:
        num_colors = max(colouring_mapping.values()) + 1 if colouring_mapping else 0
        title += f" | Coloured ({num_colors} Colours)"
    ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
    ax.axis("off")
    fig.tight_layout()
    return fig


def render_graph_plotly(
    graph: ConflictGraph,
    colouring_mapping: Optional[Dict[str, int]] = None,
) -> go.Figure:
    """
    Render interactive 2D conflict graph using Plotly.
    Supports hover tooltips, zoom, pan, and highlighting.
    """
    nx_graph = graph.to_networkx()

    if graph.num_vertices == 0:
        fig = go.Figure()
        fig.add_annotation(text="No Vertices in Graph", showarrow=False)
        return fig

    try:
        pos = nx.spring_layout(nx_graph, seed=42, k=1.0 / (graph.num_vertices ** 0.5 if graph.num_vertices > 0 else 1))
    except Exception:
        pos = nx.circular_layout(nx_graph)

    # Edge traces
    edge_x = []
    edge_y = []
    for u, v in graph.edges:
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1.5, color="#CBD5E0"),
        hoverinfo="none",
        mode="lines",
    )

    # Node traces
    node_x = []
    node_y = []
    node_text = []
    node_colors = []
    node_labels = []

    for node in nx_graph.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        deg = graph.degree(node)
        name = graph.get_vertex_name(node)
        color_idx = colouring_mapping.get(node, 0) if colouring_mapping else 0
        color_hex = PALETTE[color_idx % len(PALETTE)]
        node_colors.append(color_hex)
        node_labels.append(node)

        # Hover tooltip
        nbrs = ", ".join(sorted(graph.neighbors(node))) or "None (Isolated)"
        color_str = f"<br><b>Assigned Colour:</b> Slot {color_idx + 1}" if colouring_mapping else ""
        node_text.append(
            f"<b>Subject ID:</b> {node}<br>"
            f"<b>Name:</b> {name}<br>"
            f"<b>Degree:</b> {deg}{color_str}<br>"
            f"<b>Conflicting Neighbours:</b> {nbrs}"
        )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=node_labels,
        textposition="top center",
        hoverinfo="text",
        hovertext=node_text,
        marker=dict(
            showscale=False,
            color=node_colors,
            size=26,
            line=dict(width=2, color="#2D3748"),
        ),
    )

    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            title=dict(
                text=f"Interactive Conflict Graph (|V|={graph.num_vertices}, |E|={graph.num_edges})",
                font=dict(size=15, color="#1A202C"),
            ),
            showlegend=False,
            hovermode="closest",
            margin=dict(b=20, l=20, r=20, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor="rgba(247, 250, 252, 1)",
            paper_bgcolor="rgba(255, 255, 255, 1)",
        ),
    )
    return fig

