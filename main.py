"""
main.py — Bayesian Network Inference Pipeline
==============================================

Full pipeline runner that:
    1. Builds the 7-node respiratory disease BN
    2. Prints Markov Blankets for every node
    3. Runs 4 inference algorithms across 5 scenarios
    4. Generates dark-themed professional charts

Usage:
    python main.py

Outputs saved to ``outputs/``
"""

import sys
import os
import warnings

# Suppress noisy pgmpy deprecation and convergence warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

# CONFIGURATION: Set this to your .xlsx path to use your own data
# If None, the system uses the hardcoded medical expert model.
DATASET_PATH = "synthetic_health_data.xlsx"  # Using your synthetic dataset

# ── Ensure project root is on the path ──────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.network   import build_model, build_model_from_data, get_markov_blanket
from src.inference  import run_all
from src.benchmark  import (
    SCENARIOS,
    run_benchmark,
    generate_all_charts,
)


def main():
    print("+" + "-" * 58 + "+")
    print("|   Bayesian Network Inference - Respiratory Disease      |")
    n_scen = len(SCENARIOS)
    print(f"|   4 Algorithms - {n_scen} Scenarios - Convergence Study        |")
    print("+" + "-" * 58 + "+")

    # -- Step 1: Build model ------------------------------------------
    if DATASET_PATH and os.path.exists(DATASET_PATH):
        print(f"> Using custom dataset: {DATASET_PATH}")
        model = build_model_from_data(DATASET_PATH, verbose=True)
    else:
        if DATASET_PATH:
            print(f"! Warning: {DATASET_PATH} not found. Falling back to expert model.")
        print("> Step 1: Building Bayesian Network (Expert Model) ...")
        model = build_model(verbose=True)

    # -- Step 2: Markov Blankets --------------------------------------
    print("\n> Step 2: Markov Blankets")
    print("-" * 50)
    for node in sorted(model.nodes()):
        mb = get_markov_blanket(model, node)
        print(f"  MB({node:12s}) = {mb}")

    # -- Step 3: Quick demo query -------------------------------------
    print("\n> Step 3: Demo query - P(Asthma | Smoking=Yes, AirQuality=Poor)")
    print("-" * 60)
    demo_evidence = {"Smoking": "Yes", "AirQuality": "Poor"}
    demo_results  = run_all(model, "Asthma", demo_evidence, n_samples=5_000)
    for algo, (dist, t) in demo_results.items():
        parts = "  ".join(f"P(Asthma={k})={v:.4f}" for k, v in sorted(dist.items()))
        print(f"  {algo:25s}  {parts}  [{t:.4f}s]")

    # -- Step 4: Full benchmark ---------------------------------------
    print(f"\n> Step 4: Running full benchmark ({len(SCENARIOS)} scenarios x 4 algorithms) ...")
    print("-" * 60)
    benchmark_results = run_benchmark(model, n_samples=10_000)

    # -- Step 5: Generate charts --------------------------------------
    print("\n> Step 5: Generating visualisations ...")
    generate_all_charts(model, benchmark_results, output_dir="outputs")

    print("=" * 60)
    print("  [OK]  Pipeline complete.  Charts saved to outputs/")
    print("=" * 60)


if __name__ == "__main__":
    main()
