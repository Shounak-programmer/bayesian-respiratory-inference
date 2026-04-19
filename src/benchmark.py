"""
benchmark.py — Benchmarking & Visualisation Suite
==================================================

Automated comparison of four Bayesian inference algorithms across
five clinically meaningful query scenarios plus a convergence study.

Outputs (saved to ``outputs/``):
    1. accuracy_comparison.png   — MAE vs VE ground truth
    2. speed_comparison.png      — Execution time bar chart
    3. convergence_study.png     — LW error vs sample size
    4. network_structure.png     — DAG visualisation
    5. results_table.png         — Full results summary table
"""

from __future__ import annotations

import os
import time
import warnings
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")  # non-interactive backend

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import networkx as nx

# -- pgmpy compatibility shim ----------------------------------------
try:
    from pgmpy.models import DiscreteBayesianNetwork as BayesianNet
except ImportError:
    from pgmpy.models import BayesianNetwork as BayesianNet

# Local imports
from src.inference import (
    variable_elimination,
    belief_propagation,
    likelihood_weighting,
    rejection_sampling,
    run_all,
)


# --------------------------------------------------------------------
# Chart style
# --------------------------------------------------------------------
# Professional dark theme
DARK_BG   = "#1a1a2e"
CARD_BG   = "#16213e"
ACCENT    = "#0f3460"
COLORS    = ["#e94560", "#00b4d8", "#7209b7", "#f77f00"]
TEXT_CLR  = "#e0e0e0"
GRID_CLR  = "#2a2a4a"

plt.rcParams.update({
    "figure.facecolor":   DARK_BG,
    "axes.facecolor":     CARD_BG,
    "axes.edgecolor":     GRID_CLR,
    "axes.labelcolor":    TEXT_CLR,
    "axes.grid":          True,
    "grid.color":         GRID_CLR,
    "grid.alpha":         0.5,
    "text.color":         TEXT_CLR,
    "xtick.color":        TEXT_CLR,
    "ytick.color":        TEXT_CLR,
    "legend.facecolor":   ACCENT,
    "legend.edgecolor":   GRID_CLR,
    "font.family":        "sans-serif",
    "font.size":          11,
})


# --------------------------------------------------------------------
# Scenario definitions
# --------------------------------------------------------------------
SCENARIOS: List[Dict] = [
    {
        "name": "Predictive\n(Causes -> Effect)",
        "query": "Asthma",
        "evidence": {"Smoking": "Yes", "AirQuality": "Poor"},
        "reasoning": "predictive",
    },
    {
        "name": "Diagnostic\n(Effect -> Cause)",
        "query": "Smoking",
        "evidence": {"Cough": "Yes", "Dyspnea": "Yes"},
        "reasoning": "diagnostic",
    },
    {
        "name": "Intercausal\n(Explaining Away)",
        "query": "Genetics",
        "evidence": {"Asthma": "Yes", "Smoking": "Yes"},
        "reasoning": "intercausal",
    },
    {
        "name": "Multi-Evidence\n(3 observations)",
        "query": "Bronchitis",
        "evidence": {"Smoking": "Yes", "AirQuality": "Poor", "Cough": "Yes"},
        "reasoning": "multi-evidence",
    },
    {
        "name": "Rare Query\n(Unlikely combo)",
        "query": "Dyspnea",
        "evidence": {"Smoking": "No", "AirQuality": "Good", "Genetics": "Normal"},
        "reasoning": "rare",
    },
    {
        "name": "Heavy Multi-Evidence\n(3 Risks -> Asthma)",
        "query": "Asthma",
        "evidence": {"Smoking": "Yes", "AirQuality": "Poor", "Genetics": "Risky"},
        "reasoning": "multi-evidence-high",
    },
    {
        "name": "Reverse Inference\n(Effect -> Cause)",
        "query": "Genetics",
        "evidence": {"Asthma": "Yes"},
        "reasoning": "reverse-inference",
    },
    {
        "name": "Conditional Chain\n(Cause+Med -> Effect)",
        "query": "Cough",
        "evidence": {"Smoking": "Yes", "Bronchitis": "Yes"},
        "reasoning": "conditional-chain",
    },
]

ALGORITHMS = [
    ("Variable Elimination", variable_elimination),
    ("Belief Propagation",   belief_propagation),
    ("Likelihood Weighting", likelihood_weighting),
    ("Rejection Sampling",   rejection_sampling),
]


# --------------------------------------------------------------------
# Core benchmark runner
# --------------------------------------------------------------------
def run_benchmark(
    model: BayesianNet,
    n_samples: int = 10_000,
    output_dir: str = "outputs",
) -> dict:
    """Execute all scenarios across all algorithms.

    Returns
    -------
    results : dict
        Nested dict ``results[scenario_idx][algo_name] = (dist, time)``
    """
    os.makedirs(output_dir, exist_ok=True)
    results = {}

    for idx, sc in enumerate(SCENARIOS):
        results[idx] = {}
        for algo_name, algo_fn in ALGORITHMS:
            kwargs = {"model": model, "query_var": sc["query"],
                      "evidence": sc["evidence"]}
            if algo_fn in (likelihood_weighting, rejection_sampling):
                kwargs["n_samples"] = n_samples
            dist, elapsed = algo_fn(**kwargs)
            results[idx][algo_name] = (dist, elapsed)
            print(f"  [OK] {sc['name'].replace(chr(10),' ')} | {algo_name}: {elapsed:.4f}s")

    return results


# --------------------------------------------------------------------
# Metric: Mean Absolute Error vs VE ground truth
# --------------------------------------------------------------------
def _compute_mae(
    ground_truth: Dict[str, float], approx: Dict[str, float]
) -> float:
    """MAE between two distributions (matching keys)."""
    keys = set(ground_truth) | set(approx)
    errors = []
    for k in keys:
        errors.append(abs(ground_truth.get(k, 0.0) - approx.get(k, 0.0)))
    return np.mean(errors) if errors else 0.0


# --------------------------------------------------------------------
# Chart 1: Accuracy comparison
# --------------------------------------------------------------------
def plot_accuracy(results: dict, output_dir: str = "outputs"):
    """Bar chart of MAE vs Variable Elimination for each scenario."""
    algo_names = [a[0] for a in ALGORITHMS[1:]]   # skip VE itself
    n_scenarios = len(SCENARIOS)
    x = np.arange(n_scenarios)
    bar_w = 0.25

    fig, ax = plt.subplots(figsize=(14, 6))

    for i, algo in enumerate(algo_names):
        maes = []
        for s_idx in range(n_scenarios):
            ve_dist = results[s_idx]["Variable Elimination"][0]
            ap_dist = results[s_idx][algo][0]
            maes.append(_compute_mae(ve_dist, ap_dist))
        bars = ax.bar(x + i * bar_w, maes, bar_w, label=algo,
                      color=COLORS[i + 1], edgecolor="white", linewidth=0.5,
                      alpha=0.9, zorder=3)
        # annotate
        for bar, v in zip(bars, maes):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.002,
                    f"{v:.4f}", ha="center", va="bottom", fontsize=8,
                    color=TEXT_CLR)

    ax.set_xticks(x + bar_w)
    scenario_labels = [sc["name"] for sc in SCENARIOS]
    ax.set_xticklabels(scenario_labels, fontsize=9)
    ax.set_ylabel("Mean Absolute Error vs VE")
    ax.set_title("Accuracy Comparison (lower = better)", fontsize=14,
                 fontweight="bold", pad=15)
    ax.legend(loc="upper right", fontsize=9)
    ax.set_ylim(bottom=0)

    fig.tight_layout()
    path = os.path.join(output_dir, "accuracy_comparison.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Output] Saved {path}")
    return path


# --------------------------------------------------------------------
# Chart 2: Speed comparison
# --------------------------------------------------------------------
def plot_speed(results: dict, output_dir: str = "outputs"):
    """Grouped bar chart of execution times."""
    algo_names = [a[0] for a in ALGORITHMS]
    n_scenarios = len(SCENARIOS)
    x = np.arange(n_scenarios)
    bar_w = 0.20

    fig, ax = plt.subplots(figsize=(14, 6))

    for i, algo in enumerate(algo_names):
        times = [results[s][algo][1] for s in range(n_scenarios)]
        bars = ax.bar(x + i * bar_w, times, bar_w, label=algo,
                      color=COLORS[i], edgecolor="white", linewidth=0.5,
                      alpha=0.9, zorder=3)
        for bar, v in zip(bars, times):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.001,
                    f"{v:.3f}", ha="center", va="bottom", fontsize=7,
                    color=TEXT_CLR, rotation=45)

    ax.set_xticks(x + 1.5 * bar_w)
    scenario_labels = [sc["name"] for sc in SCENARIOS]
    ax.set_xticklabels(scenario_labels, fontsize=9)
    ax.set_ylabel("Time (seconds)")
    ax.set_title("Execution Speed Comparison", fontsize=14,
                 fontweight="bold", pad=15)
    ax.legend(loc="upper right", fontsize=9)
    ax.set_ylim(bottom=0)

    fig.tight_layout()
    path = os.path.join(output_dir, "speed_comparison.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Output] Saved {path}")
    return path


# --------------------------------------------------------------------
# Chart 3: Convergence study (LW accuracy vs sample size)
# --------------------------------------------------------------------
def plot_convergence(
    model: BayesianNet,
    output_dir: str = "outputs",
    sample_sizes: list | None = None,
    n_repeats: int = 5,
):
    """Study how LW error shrinks as sample count increases."""
    if sample_sizes is None:
        sample_sizes = [500, 1000, 2500, 5000, 10_000, 15_000, 25_000]

    query_var = "Asthma"
    evidence  = {"Smoking": "Yes", "AirQuality": "Poor"}

    # Ground truth
    ve_dist, _ = variable_elimination(model, query_var, evidence)

    mean_errors = []
    std_errors  = []

    for n in sample_sizes:
        errors = []
        for _ in range(n_repeats):
            lw_dist, _ = likelihood_weighting(model, query_var, evidence,
                                              n_samples=n)
            errors.append(_compute_mae(ve_dist, lw_dist))
        mean_errors.append(np.mean(errors))
        std_errors.append(np.std(errors))
        print(f"    n={n:>6d}  MAE={mean_errors[-1]:.5f} ± {std_errors[-1]:.5f}")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.errorbar(sample_sizes, mean_errors, yerr=std_errors,
                color=COLORS[2], marker="o", capsize=5, capthick=1.5,
                linewidth=2, markersize=7, label="LW MAE ± 1σ", zorder=3)
    ax.fill_between(
        sample_sizes,
        np.array(mean_errors) - np.array(std_errors),
        np.array(mean_errors) + np.array(std_errors),
        alpha=0.2, color=COLORS[2],
    )
    ax.set_xlabel("Number of Samples")
    ax.set_ylabel("MAE vs Variable Elimination")
    ax.set_title("Likelihood Weighting - Convergence Study",
                 fontsize=14, fontweight="bold", pad=15)
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)

    fig.tight_layout()
    path = os.path.join(output_dir, "convergence_study.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Output] Saved {path}")
    return path


# --------------------------------------------------------------------
# Chart 4: Network DAG visualisation
# --------------------------------------------------------------------
def plot_network(model: BayesianNet, output_dir: str = "outputs"):
    """Draw the DAG with node colour coded by role."""
    from src.network import EDGES

    G = nx.DiGraph(EDGES)
    roots = [n for n in G.nodes() if G.in_degree(n) == 0]
    leaves = [n for n in G.nodes() if G.out_degree(n) == 0]
    middle = [n for n in G.nodes() if n not in roots and n not in leaves]

    fig, ax = plt.subplots(figsize=(10, 7))

    # Hierarchical Layout to prevent overlaps
    pos = {
        "AirQuality": (-1, 1),
        "Smoking":    ( 0, 1),
        "Genetics":   ( 1, 1),
        "Bronchitis": (-0.5, 0),
        "Asthma":     ( 0.5, 0),
        "Dyspnea":    (-0.5, -1),
        "Cough":      ( 0.5, -1),
    }

    # Draw
    node_colors = []
    for n in G.nodes():
        if n in roots:
            node_colors.append(COLORS[0])
        elif n in leaves:
            node_colors.append(COLORS[1])
        else:
            node_colors.append(COLORS[2])

    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#555577",
                           arrows=True, arrowsize=20, width=2,
                           connectionstyle="arc3,rad=0.1",
                           min_source_margin=20, min_target_margin=20)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors,
                           node_size=2200, edgecolors="white", linewidths=2)
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=10,
                            font_color="white", font_weight="bold")

    # Legend
    from matplotlib.patches import Patch
    legend_elems = [
        Patch(facecolor=COLORS[0], edgecolor="white", label="Root nodes"),
        Patch(facecolor=COLORS[2], edgecolor="white", label="Hidden nodes"),
        Patch(facecolor=COLORS[1], edgecolor="white", label="Leaf nodes"),
    ]
    ax.legend(handles=legend_elems, loc="lower right", fontsize=10)
    ax.set_title("Respiratory Disease Bayesian Network",
                 fontsize=14, fontweight="bold", pad=15)
    ax.margins(0.20)
    ax.axis("off")

    fig.tight_layout()
    path = os.path.join(output_dir, "network_structure.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Output] Saved {path}")
    return path


# --------------------------------------------------------------------
# Chart 5: Full results summary table
# --------------------------------------------------------------------
def plot_results_table(results: dict, output_dir: str = "outputs"):
    """Render a publication-quality results table as an image."""
    algo_names = [a[0] for a in ALGORITHMS]
    rows = []

    for s_idx, sc in enumerate(SCENARIOS):
        label = sc["name"].replace("\n", " ")
        ve_dist = results[s_idx]["Variable Elimination"][0]

        for algo in algo_names:
            dist, t = results[s_idx][algo]
            mae = _compute_mae(ve_dist, dist) if algo != "Variable Elimination" else 0.0
            # First state probability (e.g. P(Query=Yes))
            first_key = sorted(dist.keys())[0]
            rows.append([
                label, sc["query"], algo,
                f"{dist.get(first_key, 0):.4f}",
                f"{mae:.5f}" if algo != "Variable Elimination" else "-",
                f"{t:.4f}",
            ])

    fig, ax = plt.subplots(figsize=(16, max(6, 0.35 * len(rows) + 2)))
    ax.axis("off")

    col_labels = ["Scenario", "Query", "Algorithm",
                  "P(Q=Yes)", "MAE vs VE", "Time (s)"]
    table = ax.table(
        cellText=rows, colLabels=col_labels,
        loc="center", cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.4)

    # Style header
    for j in range(len(col_labels)):
        cell = table[0, j]
        cell.set_facecolor(ACCENT)
        cell.set_text_props(color="white", fontweight="bold")

    # Alternate row colors
    for i in range(1, len(rows) + 1):
        for j in range(len(col_labels)):
            cell = table[i, j]
            cell.set_facecolor(CARD_BG if i % 2 == 0 else DARK_BG)
            cell.set_text_props(color=TEXT_CLR)
            cell.set_edgecolor(GRID_CLR)

    ax.set_title("Complete Inference Results Summary",
                 fontsize=14, fontweight="bold", pad=20, color=TEXT_CLR)
    fig.patch.set_facecolor(DARK_BG)

    fig.tight_layout()
    path = os.path.join(output_dir, "results_table.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Output] Saved {path}")
    return path


# --------------------------------------------------------------------
# High-level: generate all charts
# --------------------------------------------------------------------
def generate_all_charts(
    model: BayesianNet,
    results: dict,
    output_dir: str = "outputs",
):
    """Produce every chart and save to *output_dir*."""
    print("\n[Graphics] Generating charts ...")
    plot_network(model, output_dir)
    plot_accuracy(results, output_dir)
    plot_speed(results, output_dir)
    plot_convergence(model, output_dir)
    plot_results_table(results, output_dir)
    print("[OK] All charts saved.\n")
