"""
network.py — Bayesian Network Model (Respiratory Disease Domain)
================================================================

Constructs a 7-node Directed Acyclic Graph (DAG) with medically
meaningful Conditional Probability Distributions (CPDs):

    Smoking ──┐          ┌── Genetics
              ↓          ↓
  AirQuality → Asthma ←──┘
              ↘ Bronchitis ──→ Cough
                Asthma ───────→ Dyspnea

Nodes
-----
- Smoking        (root)  — Binary: Yes / No
- AirQuality     (root)  — Binary: Poor / Good
- Genetics       (root)  — Binary: Risky / Normal
- Asthma         (child of Smoking, AirQuality, Genetics)
- Bronchitis     (child of Smoking, AirQuality)
- Dyspnea        (child of Asthma)
- Cough          (child of Asthma, Bronchitis)

Compatibility
-------------
Supports pgmpy < 1.0 (BayesianNetwork) and >= 1.0 (DiscreteBayesianNetwork).
"""

import warnings
import networkx as nx

# -- pgmpy compatibility shim ----------------------------------------
try:
    from pgmpy.models import DiscreteBayesianNetwork as BayesianNet
except ImportError:
    from pgmpy.models import BayesianNetwork as BayesianNet

from pgmpy.factors.discrete import TabularCPD
from pgmpy.estimators import MaximumLikelihoodEstimator
import pandas as pd


# --------------------------------------------------------------------
# DAG structure
# --------------------------------------------------------------------
EDGES = [
    ("Smoking",    "Asthma"),
    ("Smoking",    "Bronchitis"),
    ("AirQuality", "Asthma"),
    ("AirQuality", "Bronchitis"),
    ("Genetics",   "Asthma"),
    ("Asthma",     "Dyspnea"),
    ("Bronchitis", "Dyspnea"),
    ("AirQuality", "Dyspnea"),
    ("Asthma",     "Cough"),
    ("Bronchitis", "Cough"),
]


def _build_cpds():
    """Return the list of TabularCPD objects for the respiratory model.

    All probabilities are illustrative but medically plausible.
    State ordering: index 0 = Yes/Poor/Risky/Present, index 1 = No/Good/Normal/Absent
    """
    # ── Root nodes ──────────────────────────────────────────────────
    cpd_smoking = TabularCPD(
        variable="Smoking",
        variable_card=2,
        values=[[0.35], [0.65]],             # P(Smoking=Yes)=0.35
        state_names={"Smoking": ["Yes", "No"]},
    )

    cpd_air = TabularCPD(
        variable="AirQuality",
        variable_card=2,
        values=[[0.40], [0.60]],             # P(Poor)=0.40
        state_names={"AirQuality": ["Poor", "Good"]},
    )

    cpd_genetics = TabularCPD(
        variable="Genetics",
        variable_card=2,
        values=[[0.20], [0.80]],             # P(Risky)=0.20
        state_names={"Genetics": ["Risky", "Normal"]},
    )

    # ── Asthma — depends on Smoking, AirQuality, Genetics ──────────
    # 2×2×2 = 8 parent configurations
    cpd_asthma = TabularCPD(
        variable="Asthma",
        variable_card=2,
        values=[
            # Smoking:   Yes   Yes   Yes   Yes   No    No    No    No
            # AirQual:   Poor  Poor  Good  Good  Poor  Poor  Good  Good
            # Genetics:  Risky Norm  Risky Norm  Risky Norm  Risky Norm
            [0.85, 0.65, 0.70, 0.40, 0.60, 0.30, 0.35, 0.05],  # Asthma=Yes
            [0.15, 0.35, 0.30, 0.60, 0.40, 0.70, 0.65, 0.95],  # Asthma=No
        ],
        evidence=["Smoking", "AirQuality", "Genetics"],
        evidence_card=[2, 2, 2],
        state_names={
            "Asthma":     ["Yes", "No"],
            "Smoking":    ["Yes", "No"],
            "AirQuality": ["Poor", "Good"],
            "Genetics":   ["Risky", "Normal"],
        },
    )

    # ── Bronchitis — depends on Smoking, AirQuality ────────────────
    cpd_bronchitis = TabularCPD(
        variable="Bronchitis",
        variable_card=2,
        values=[
            # Smoking:  Yes   Yes   No    No
            # AirQual:  Poor  Good  Poor  Good
            [0.75, 0.45, 0.50, 0.10],   # Bronchitis=Yes
            [0.25, 0.55, 0.50, 0.90],   # Bronchitis=No
        ],
        evidence=["Smoking", "AirQuality"],
        evidence_card=[2, 2],
        state_names={
            "Bronchitis": ["Yes", "No"],
            "Smoking":    ["Yes", "No"],
            "AirQuality": ["Poor", "Good"],
        },
    )

    # ── Dyspnea — depends on Asthma, Bronchitis, AirQuality ──────────
    cpd_dyspnea = TabularCPD(
        variable="Dyspnea",
        variable_card=2,
        values=[
            # Asthma:    Yes   Yes   Yes   Yes   No    No    No    No
            # Bronchitis:Yes   Yes   No    No    Yes   Yes   No    No
            # AirQual:   Poor  Good  Poor  Good  Poor  Good  Poor  Good
            [0.95, 0.80, 0.85, 0.60, 0.70, 0.45, 0.35, 0.10],   # Dyspnea=Yes
            [0.05, 0.20, 0.15, 0.40, 0.30, 0.55, 0.65, 0.90],   # Dyspnea=No
        ],
        evidence=["Asthma", "Bronchitis", "AirQuality"],
        evidence_card=[2, 2, 2],
        state_names={
            "Dyspnea":    ["Yes", "No"],
            "Asthma":     ["Yes", "No"],
            "Bronchitis": ["Yes", "No"],
            "AirQuality": ["Poor", "Good"],
        },
    )

    # ── Cough — depends on Asthma, Bronchitis ─────────────────────
    cpd_cough = TabularCPD(
        variable="Cough",
        variable_card=2,
        values=[
            # Asthma: Yes  Yes  No   No
            # Bronch: Yes  No   Yes  No
            [0.90, 0.70, 0.75, 0.10],   # Cough=Yes
            [0.10, 0.30, 0.25, 0.90],   # Cough=No
        ],
        evidence=["Asthma", "Bronchitis"],
        evidence_card=[2, 2],
        state_names={
            "Cough":      ["Yes", "No"],
            "Asthma":     ["Yes", "No"],
            "Bronchitis": ["Yes", "No"],
        },
    )

    return [cpd_smoking, cpd_air, cpd_genetics,
            cpd_asthma, cpd_bronchitis, cpd_dyspnea, cpd_cough]


# --------------------------------------------------------------------
# Public API
# --------------------------------------------------------------------
def build_model(verbose: bool = True) -> BayesianNet:
    """Construct, validate, and return the respiratory-disease BN.

    Parameters
    ----------
    verbose : bool
        If True, print model summary to stdout.

    Returns
    -------
    model : BayesianNet
        A fully parameterised Bayesian Network ready for inference.
    """
    model = BayesianNet(EDGES)

    for cpd in _build_cpds():
        model.add_cpds(cpd)

    # Validate the model — raises if CPDs are inconsistent
    assert model.check_model(), "Model validation failed!"

    if verbose:
        print("=" * 60)
        print("  Respiratory Disease Bayesian Network")
        print("=" * 60)
        print(f"  Nodes  : {sorted(model.nodes())}")
        print(f"  Edges  : {list(model.edges())}")
        print(f"  CPDs   : {len(model.get_cpds())}")
        print("=" * 60)

    return model


def build_model_from_data(file_path: str, verbose: bool = True) -> BayesianNet:
    """Read an Excel file and estimate CPDs from the data.

    Parameters
    ----------
    file_path : str
        Path to the .xlsx file.
    """
    if verbose:
        print(f"> Loading dataset: {file_path}")

    # Load data
    df = pd.read_excel(file_path)

    # Validate columns
    required_nodes = {"Smoking", "AirQuality", "Genetics", "Asthma",
                      "Bronchitis", "Dyspnea", "Cough"}
    missing = required_nodes - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")

    # Initialize model with the standard DAG architecture
    model = BayesianNet(EDGES)

    # Estimate CPDs using Maximum Likelihood
    if verbose:
        print("> Estimating parameters (Maximum Likelihood) ...")
    model.fit(df, estimator=MaximumLikelihoodEstimator)

    # Validate and return
    assert model.check_model(), "Estimated model validation failed!"
    if verbose:
        print("= Model successfully learned from data. =")
    return model


def get_markov_blanket(model: BayesianNet, node: str) -> list:
    """Return the Markov Blanket of *node* in the model.

    The Markov Blanket consists of the node's parents, children,
    and co-parents (other parents of its children).

    Parameters
    ----------
    model : BayesianNet
        The Bayesian Network.
    node  : str
        Name of the target node.

    Returns
    -------
    blanket : list[str]
        Sorted list of nodes in the Markov Blanket.
    """
    g = model.to_directed()
    parents   = set(g.predecessors(node))
    children  = set(g.successors(node))
    coparents = set()
    for child in children:
        coparents |= set(g.predecessors(child))
    coparents.discard(node)

    blanket = sorted(parents | children | coparents)
    return blanket


# --------------------------------------------------------------------
# Quick test
# --------------------------------------------------------------------
if __name__ == "__main__":
    m = build_model()
    for node in sorted(m.nodes()):
        mb = get_markov_blanket(m, node)
        print(f"  Markov Blanket({node:12s}) = {mb}")
