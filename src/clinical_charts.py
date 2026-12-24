# Interactive Plotly chart generation routines adhering to Clinical Light theme.

import plotly.graph_objects as go
import numpy as np
import pandas as pd
from src.simulation_engine import LOOKUP_DF, HOLDOUT_DF, SWAP_DF, compute_decision_curve

CLINICAL_PLOTLY_LAYOUT = dict(
    template="plotly_white",
    paper_bgcolor="#ffffff",
    plot_bgcolor="#ffffff",
    font=dict(family="Inter, sans-serif", color="#0f172a", size=12),
    title_font=dict(family="Newsreader, Georgia, serif", color="#0f172a", size=15),
    margin=dict(l=54, r=16, t=65, b=85),
    xaxis=dict(
        gridcolor="#f1f5f9",
        linecolor="#cbd5e1",
        zerolinecolor="#e2e8f0",
        tickfont=dict(family="Inter, sans-serif", size=11, color="#475569"),
    ),
    yaxis=dict(
        gridcolor="#f1f5f9",
        linecolor="#cbd5e1",
        zerolinecolor="#e2e8f0",
        tickfont=dict(family="Inter, sans-serif", size=11, color="#475569"),
    ),
    legend=dict(
        # Anchored to the bottom edge of the chart so it never meets the axis title.
        orientation="h",
        yref="container",
        yanchor="bottom",
        y=0.02,
        xref="container",
        xanchor="center",
        x=0.5,
        # A fixed entry width keeps names whole when the web font loads after the first draw.
        entrywidth=205,
        bgcolor="rgba(255,255,255,0.95)",
        bordercolor="#e2e8f0",
        borderwidth=1,
    ),
)


# Mark the selected budget with a dotted line and a label above the plot, clear of the curves.
def add_budget_marker(fig: go.Figure, capacity_pct: int, label: str) -> None:
    fig.add_vline(x=capacity_pct, line_width=1.5, line_dash="dot", line_color="#0369a1")
    # Near either end the label opens towards the middle so it stays inside the chart.
    xanchor = "left" if capacity_pct < 20 else "right" if capacity_pct > 35 else "center"
    fig.add_annotation(
        x=capacity_pct, y=1, yref="paper", xanchor=xanchor, yanchor="bottom", text=label, showarrow=False
    )


# Build cumulative case capture (gain) chart across screening capacities.
def build_capacity_gain_chart(selected_capacity_pct: int = 20) -> go.Figure:
    df_sub = LOOKUP_DF[(LOOKUP_DF["capacity_pct"] >= 5) & (LOOKUP_DF["capacity_pct"] <= 50)].copy()

    fig = go.Figure()

    # Random baseline
    fig.add_trace(
        go.Scatter(
            x=df_sub["capacity_pct"],
            y=df_sub["found_rand"],
            mode="lines",
            name="Random Baseline",
            line=dict(color="#94a3b8", dash="dash", width=1.8),
        )
    )

    # Model A
    fig.add_trace(
        go.Scatter(
            x=df_sub["capacity_pct"],
            y=df_sub["found_a"],
            mode="lines+markers",
            name="Model A (Diagnosis Only)",
            line=dict(color="#64748b", width=2.2),
            marker=dict(size=4),
        )
    )

    # Model B
    fig.add_trace(
        go.Scatter(
            x=df_sub["capacity_pct"],
            y=df_sub["found_b"],
            mode="lines+markers",
            name="Model B (Combined Biomarker)",
            line=dict(color="#0284c7", width=2.4),
            marker=dict(size=4),
        )
    )

    # Selected capacity indicator line
    add_budget_marker(fig, selected_capacity_pct, f"Selected Budget: {selected_capacity_pct}%")

    fig.update_layout(**CLINICAL_PLOTLY_LAYOUT)
    fig.update_layout(
        title=dict(text="Screening Capacity vs Potential Cases<br><sup>Holdout Cohort N = 4,698</sup>", x=0.02, y=0.96),
        xaxis_title="Screening Capacity<br>(% of Undiagnosed Population)",
        xaxis_range=[3, 52],
        yaxis_title="Potential Undiagnosed Cases<br>Detected (HbA1c >= 6.5%)",
        height=400,
    )
    return fig


# Build Number Needed to Screen (NNS) chart across budget capacities.
def build_nns_chart(selected_capacity_pct: int = 20) -> go.Figure:
    df_sub = LOOKUP_DF[(LOOKUP_DF["capacity_pct"] >= 5) & (LOOKUP_DF["capacity_pct"] <= 50)].copy()

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df_sub["capacity_pct"],
            y=df_sub["nns_rand"],
            mode="lines",
            name="Random Baseline (NNS = 40.5)",
            line=dict(color="#94a3b8", dash="dash", width=1.8),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df_sub["capacity_pct"],
            y=df_sub["nns_a"],
            mode="lines",
            name="Model A (Diagnosis Only)",
            line=dict(color="#64748b", width=2.2),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df_sub["capacity_pct"],
            y=df_sub["nns_b"],
            mode="lines",
            name="Model B (Combined Biomarker)",
            line=dict(color="#0284c7", width=2.4),
        )
    )

    add_budget_marker(fig, selected_capacity_pct, f"Current: {selected_capacity_pct}%")

    fig.update_layout(**CLINICAL_PLOTLY_LAYOUT)
    fig.update_layout(
        title=dict(text="Number Needed to Screen (NNS)<br><sup>Per Potential Case Detected</sup>", x=0.02, y=0.96),
        xaxis_title="Screening Capacity<br>(% of Population)",
        xaxis_range=[3, 52],
        yaxis_title="Lab Tests Required per Case<br>Found (Lower is Better)",
        height=400,
    )
    return fig


# Build 61-person margin swap bar comparison chart.
def build_margin_swap_comparison_chart() -> go.Figure:
    categories = [
        "Model A Exclusive<br>(n = 61 dropped by B)",
        "Uninformed Random<br>Baseline (N = 4,698)",
        "Model B Exclusive<br>(n = 61 rescued by B)",
        "Consensus Core<br>(n = 878 shared)",
    ]
    hit_rates = [1.64, 2.47, 4.92, 5.92]
    case_labels = [
        "1 / 61 cases<br>(1.64%)<br>Below<br>random<br>chance!",
        "2.47% base<br>prevalence",
        "3 / 61 cases<br>(4.92%)<br>3.0x Model A<br>yield",
        "52 / 878<br>cases<br>(5.92%)",
    ]
    colors = ["#94a3b8", "#cbd5e1", "#0284c7", "#0369a1"]

    fig = go.Figure(
        data=[
            go.Bar(
                x=categories,
                y=hit_rates,
                showlegend=False,
                marker=dict(color=colors, line=dict(width=1, color="rgba(15, 23, 42, 0.15)")),
                width=0.52,
            )
        ]
    )

    fig.update_layout(**CLINICAL_PLOTLY_LAYOUT)
    fig.update_layout(
        title=dict(text="The 61-Person Boundary Swap<br><sup>PPV Hit Rate by Queue Segment</sup>", x=0.02, y=0.96),
        yaxis_title="Positive Predictive Value / Hit Rate (%)",
        yaxis_range=[0, 8.5],
        height=440,
        dragmode=False,
    )
    fig.add_hline(y=2.47, line_dash="dot", line_color="#64748b")
    # The line is named in the legend because the space beside it holds the bar labels.
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="lines",
            name="Holdout Base Prevalence (2.47%)",
            line=dict(color="#64748b", dash="dot", width=2),
        )
    )
    # Labels start above both the bar and the prevalence line.
    for category, rate, label, shift in zip(categories, hit_rates, case_labels, [-3, 3, 0, 0]):
        fig.add_annotation(
            x=category,
            y=max(rate, 2.47),
            text=label,
            xshift=shift,
            yanchor="bottom",
            showarrow=False,
            font=dict(size=10),
        )
    return fig


# Build quadrant scatter plot of joint priority ranking.
def build_joint_ranking_scatter() -> go.Figure:
    fig = go.Figure()

    # Shared consensus (both <= 939)
    mask_both = (HOLDOUT_DF["rank_dx"] <= 939) & (HOLDOUT_DF["rank_full"] <= 939)
    both_df = HOLDOUT_DF[mask_both]
    fig.add_trace(
        go.Scatter(
            x=both_df["rank_full"],
            y=both_df["rank_dx"],
            mode="markers",
            name="Consensus Core (n = 878)",
            marker=dict(size=4, color="#cbd5e1", opacity=0.7),
        )
    )

    # Model A only
    mask_only_a = (HOLDOUT_DF["rank_dx"] <= 939) & (HOLDOUT_DF["rank_full"] > 939)
    only_a_df = HOLDOUT_DF[mask_only_a]
    fig.add_trace(
        go.Scatter(
            x=only_a_df["rank_full"],
            y=only_a_df["rank_dx"],
            mode="markers",
            name="Model A Exclusive (n = 61)",
            marker=dict(size=6, color="#94a3b8", symbol="diamond"),
        )
    )

    # Model B only
    mask_only_b = (HOLDOUT_DF["rank_full"] <= 939) & (HOLDOUT_DF["rank_dx"] > 939)
    only_b_df = HOLDOUT_DF[mask_only_b]
    fig.add_trace(
        go.Scatter(
            x=only_b_df["rank_full"],
            y=only_b_df["rank_dx"],
            mode="markers",
            name="Model B Exclusive (n = 61)",
            marker=dict(size=6, color="#0284c7", symbol="circle"),
        )
    )

    # 3 Rescued True Positives. The stars sit too close together for separate labels, so the legend names them.
    rescued_true = only_b_df[only_b_df["potential_case"] == 1]
    fig.add_trace(
        go.Scatter(
            x=rescued_true["rank_full"],
            y=rescued_true["rank_dx"],
            mode="markers",
            name="3 Rescued Cases (HbA1c >= 6.5%)",
            marker=dict(size=12, color="#0369a1", symbol="star", line=dict(color="#0f172a", width=1.5)),
        )
    )

    fig.add_vline(x=939, line_width=1.5, line_dash="dash", line_color="#0f172a")
    fig.add_hline(y=939, line_width=1.5, line_dash="dash", line_color="#0f172a")

    fig.update_layout(**CLINICAL_PLOTLY_LAYOUT)
    fig.update_layout(
        title=dict(text="Joint Priority Ranking<br><sup>K = 939 Threshold Comparison</sup>", x=0.02, y=0.96),
        xaxis_title="Model B Priority Rank (1 to 4,698)",
        yaxis_title="Model A Priority Rank (1 to 4,698)",
        height=440,
    )
    return fig


# Build health equity sensitivity gap chart by insurance status.
def build_equity_bar_chart() -> go.Figure:
    groups = ["Insured<br>(N = 4,268;<br>102 cases)", "Uninsured<br>(N = 422;<br>13 cases)"]
    sens_a = [50.0, 15.4]
    sens_b = [51.0, 23.1]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=groups,
            x=sens_a,
            name="Model A (Diagnosis Only)",
            orientation="h",
            marker=dict(color="#64748b"),
            text=["50.0% (51 cases)", "15.4% (2 cases)"],
            textposition="auto",
            textangle=0,
            constraintext="none",
            textfont=dict(size=11),
        )
    )
    fig.add_trace(
        go.Bar(
            y=groups,
            x=sens_b,
            name="Model B (Combined Biomarker)",
            orientation="h",
            marker=dict(color="#0284c7"),
            text=["51.0% (52 cases)", "23.1% (3 cases,<br>+1 rescued)"],
            textposition="auto",
            textangle=0,
            constraintext="none",
            textfont=dict(size=11),
        )
    )

    fig.update_layout(**CLINICAL_PLOTLY_LAYOUT)
    fig.update_layout(
        title=dict(text="Disparity Audit by Health Insurance<br><sup>Screening Sensitivity Gap at 20% Budget</sup>", x=0.02, y=0.96),
        xaxis_title="Sensitivity (% of Latent Cases<br>Detected at 20% Budget)",
        xaxis_range=[0, 70],
        barmode="group",
        height=400,
        dragmode=False,
    )
    return fig


# Build Decision Curve Analysis (DCA) Net Benefit chart.
def build_decision_curve_plot() -> go.Figure:
    dca = compute_decision_curve()

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dca["thresholds"] * 100,
            y=dca["net_benefit_none"],
            mode="lines",
            name="Treat None (Net Benefit = 0)",
            line=dict(color="#cbd5e1", dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=dca["thresholds"] * 100,
            y=dca["net_benefit_all"],
            mode="lines",
            name="Treat All",
            line=dict(color="#94a3b8", width=1.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=dca["thresholds"] * 100,
            y=dca["net_benefit_a"],
            mode="lines",
            name="Model A (Diagnosis Only)",
            line=dict(color="#64748b", width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=dca["thresholds"] * 100,
            y=dca["net_benefit_b"],
            mode="lines",
            name="Model B (Combined Biomarker)",
            line=dict(color="#0284c7", width=2.4),
        )
    )

    fig.update_layout(**CLINICAL_PLOTLY_LAYOUT)
    fig.update_layout(
        title=dict(text="Decision Curve Analysis<br><sup>Net Monetary Benefit vs Risk Threshold</sup>", x=0.02, y=0.96),
        xaxis_title="Risk Threshold Probability pt (%)",
        yaxis_title="Net Benefit (Standardized Units)",
        yaxis_range=[-0.005, 0.025],
        height=400,
    )
    return fig
