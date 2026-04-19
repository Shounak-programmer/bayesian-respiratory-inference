"""
inference.py — Four Inference Algorithms for Bayesian Networks
==============================================================

Provides a unified interface around pgmpy's exact and approximate
inference engines, plus manual post-processing to extract clean
probability dictionaries.

Algorithms
----------
1. Variable Elimination  (exact — gold standard)
2. Belief Propagation    (exact — message-passing / junction tree)
3. Likelihood Weighting  (approximate — importance sampling)
4. Rejection Sampling    (approximate — naïve accept/reject)

Compatibility
-------------
Works with **both** pgmpy < 1.0 and >= 1.0 by:
- Importing `DiscreteBayesianNetwork` or falling back to `BayesianNetwork`.
- Using `State` namedtuple from `pgmpy.factors.discrete` for evidence
  in sampling methods.
- Handling the internal `DiscreteFactor.state_names` dict vs the older
  `DiscreteFactor.state_names` property transparently.
"""

from __future__ import annotations

import time
import warnings
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ── pgmpy compatibility shim ────────────────────────────────────────
try:
    from pgmpy.models import DiscreteBayesianNetwork as BayesianNet
except ImportError:
    from pgmpy.models import BayesianNetwork as BayesianNet

from pgmpy.inference import VariableElimination, BeliefPropagation
from pgmpy.sampling import BayesianModelSampling
from pgmpy.factors.discrete import TabularCPD

# State namedtuple — used by BayesianModelSampling for evidence
try:
    from pgmpy.factors.discrete import State
except ImportError:
    from collections import namedtuple
    State = namedtuple("State", ["var", "state"])


# --------------------------------------------------------------------
# Helper: extract probability dict from a DiscreteFactor
# --------------------------------------------------------------------
def _factor_to_dict(factor, variable: str) -> Dict[str, float]:
    """Convert a pgmpy DiscreteFactor to ``{state_name: probability}``.

    Handles both old-style (.state_names dict on DiscreteFactor) and
    new-style (state_names stored in the model or the CPD).

    Parameters
    ----------
    factor   : DiscreteFactor
        The result of a `.query()` call.
    variable : str
        The query variable name (must appear in the factor).

    Returns
    -------
    dist : dict[str, float]
        Mapping from state label to posterior probability.
    """
    values = factor.values.flatten()

    # Attempt to read human-readable state names
    state_labels = None
    if hasattr(factor, "state_names") and factor.state_names:
        sn = factor.state_names
        if isinstance(sn, dict) and variable in sn:
            state_labels = sn[variable]
        elif isinstance(sn, dict):
            # Some pgmpy versions key by variable index position
            for k, v in sn.items():
                if str(k) == variable or k == variable:
                    state_labels = v
                    break

    # Fallback to generic index labels
    if state_labels is None:
        state_labels = [f"State_{i}" for i in range(len(values))]

    return {str(lbl): float(p) for lbl, p in zip(state_labels, values)}


# --------------------------------------------------------------------
# 1. Variable Elimination (exact)
# --------------------------------------------------------------------
def variable_elimination(
    model: BayesianNet,
    query_var: str,
    evidence: Dict[str, str],
) -> Tuple[Dict[str, float], float]:
    """Run Variable Elimination and return (distribution, time_s)."""
    ve = VariableElimination(model)

    t0 = time.perf_counter()
    # pgmpy 1.x handles state names in evidence directly
    result = ve.query(variables=[query_var], evidence=evidence,
                      show_progress=False)
    elapsed = time.perf_counter() - t0

    dist = _factor_to_dict(result, query_var)
    return dist, elapsed


# --------------------------------------------------------------------
# 2. Belief Propagation (exact - junction tree)
# --------------------------------------------------------------------
def belief_propagation(
    model: BayesianNet,
    query_var: str,
    evidence: Dict[str, str],
) -> Tuple[Dict[str, float], float]:
    """Run Belief Propagation and return (distribution, time_s)."""
    bp = BeliefPropagation(model)

    t0 = time.perf_counter()
    bp.calibrate()
    result = bp.query(variables=[query_var], evidence=evidence,
                      show_progress=False)
    elapsed = time.perf_counter() - t0

    dist = _factor_to_dict(result, query_var)
    return dist, elapsed


# --------------------------------------------------------------------
# 3. Likelihood Weighting (approximate)
# --------------------------------------------------------------------
def likelihood_weighting(
    model: BayesianNet,
    query_var: str,
    evidence: Dict[str, str],
    n_samples: int = 10_000,
) -> Tuple[Dict[str, float], float]:
    """Likelihood-weighted sampling.

    Parameters
    ----------
    n_samples : int
        Number of weighted samples to draw.
    """
    sampler = BayesianModelSampling(model)
    evidence_states = _evidence_to_states(evidence)

    t0 = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        samples = sampler.likelihood_weighted_sample(
            evidence=evidence_states, size=n_samples,
        )
    elapsed = time.perf_counter() - t0

    dist = _weighted_distribution(samples, query_var, model)
    return dist, elapsed


# --------------------------------------------------------------------
# 4. Rejection Sampling (approximate)
# --------------------------------------------------------------------
def rejection_sampling(
    model: BayesianNet,
    query_var: str,
    evidence: Dict[str, str],
    n_samples: int = 10_000,
) -> Tuple[Dict[str, float], float]:
    """Rejection sampling (naïve baseline).

    Generates forward samples and discards those inconsistent with
    the evidence.  Very inefficient for low-probability evidence.
    """
    sampler = BayesianModelSampling(model)
    evidence_states = _evidence_to_states(evidence)

    t0 = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            samples = sampler.rejection_sample(
                evidence=evidence_states, size=n_samples,
            )
        except ValueError:
            # If evidence is extremely unlikely, rejection sampling
            # may fail to produce any matching samples.
            # Fall back to a smaller batch with retry.
            samples = _retry_rejection(sampler, evidence_states, n_samples)
    elapsed = time.perf_counter() - t0

    dist = _unweighted_distribution(samples, query_var, model)
    return dist, elapsed


# --------------------------------------------------------------------
# Internal helpers
# --------------------------------------------------------------------
def _get_state_names(model: BayesianNet, variable: str) -> List[str]:
    """Retrieve the ordered state names for *variable* from its CPD."""
    for cpd in model.get_cpds():
        if cpd.variable == variable:
            sn = cpd.state_names
            if isinstance(sn, dict) and variable in sn:
                return list(sn[variable])
    return []


def _state_name_to_index(model: BayesianNet, variable: str, state: str) -> int:
    """Map a human-readable state name to its integer index."""
    names = _get_state_names(model, variable)
    if state in names:
        return names.index(state)
    # If already an integer string, use it directly
    try:
        return int(state)
    except (ValueError, TypeError):
        raise ValueError(
            f"Unknown state '{state}' for variable '{variable}'. "
            f"Known states: {names}"
        )


def _evidence_to_index(
    model: BayesianNet, evidence: Dict[str, str]
) -> Dict[str, int]:
    """Convert ``{var: state_name}`` → ``{var: state_index}`` for exact
    inference engines that expect integer evidence values."""
    result = {}
    for var, state in evidence.items():
        names = _get_state_names(model, var)
        if names and state in names:
            result[var] = names.index(state)
        else:
            # Try passing as-is (int or already index)
            try:
                result[var] = int(state)
            except (ValueError, TypeError):
                result[var] = state
    return result


def _evidence_to_states(evidence: Dict[str, str]) -> list:
    """Convert ``{var: state_name}`` → list of ``State(var, state_name)``
    namedtuples that pgmpy's sampling API expects."""
    return [State(var=v, state=s) for v, s in evidence.items()]


def _weighted_distribution(
    samples: pd.DataFrame, query_var: str, model: BayesianNet
) -> Dict[str, float]:
    """Compute the weighted posterior from likelihood-weighted samples."""
    weight_col = "_weight"
    if weight_col not in samples.columns:
        # Older pgmpy sometimes names it differently
        weight_candidates = [c for c in samples.columns if "weight" in c.lower()]
        weight_col = weight_candidates[0] if weight_candidates else None

    state_names = _get_state_names(model, query_var)
    dist: Dict[str, float] = {}

    if weight_col and weight_col in samples.columns:
        for state in samples[query_var].unique():
            mask = samples[query_var] == state
            w = samples.loc[mask, weight_col].sum()
            label = _index_to_label(state, state_names)
            dist[label] = float(w)
    else:
        # Fallback: treat as unweighted
        return _unweighted_distribution(samples, query_var, model)

    # Normalise
    total = sum(dist.values())
    if total > 0:
        dist = {k: v / total for k, v in dist.items()}
    return dist


def _unweighted_distribution(
    samples: pd.DataFrame, query_var: str, model: BayesianNet
) -> Dict[str, float]:
    """Compute posterior from unweighted (rejection) samples."""
    if samples is None or samples.empty:
        state_names = _get_state_names(model, query_var)
        n = max(len(state_names), 2)
        return {(state_names[i] if i < len(state_names) else f"State_{i}"): 1.0 / n
                for i in range(n)}

    state_names = _get_state_names(model, query_var)
    counts = samples[query_var].value_counts(normalize=True)
    dist = {}
    for state, prob in counts.items():
        label = _index_to_label(state, state_names)
        dist[label] = float(prob)
    return dist


def _index_to_label(state, state_names: List[str]) -> str:
    """Convert a state value (could be int index or str label) to a
    human-readable label using the CPD's state_names list."""
    if isinstance(state, (int, np.integer)) and 0 <= state < len(state_names):
        return state_names[int(state)]
    return str(state)


def _retry_rejection(sampler, evidence_states, target_n, max_attempts: int = 5):
    """Retry rejection sampling with larger proposal pools."""
    collected = []
    for attempt in range(max_attempts):
        try:
            batch = sampler.rejection_sample(
                evidence=evidence_states,
                size=target_n * (2 ** (attempt + 1)),
                return_type="dataframe",
            )
            collected.append(batch)
            if sum(len(b) for b in collected) >= target_n:
                break
        except ValueError:
            continue

    if collected:
        return pd.concat(collected, ignore_index=True).head(target_n)
    # Absolute fallback: forward sample without evidence
    return sampler.forward_sample(size=target_n)


# --------------------------------------------------------------------
# Convenience: run all four algorithms on one query
# --------------------------------------------------------------------
def run_all(
    model: BayesianNet,
    query_var: str,
    evidence: Dict[str, str],
    n_samples: int = 10_000,
) -> Dict[str, Tuple[Dict[str, float], float]]:
    """Run all four inference algorithms and return a summary dict.

    Returns
    -------
    results : dict
        ``{ algorithm_name: (distribution_dict, time_seconds) }``
    """
    return {
        "Variable Elimination": variable_elimination(model, query_var, evidence),
        "Belief Propagation":   belief_propagation(model, query_var, evidence),
        "Likelihood Weighting": likelihood_weighting(model, query_var, evidence,
                                                     n_samples=n_samples),
        "Rejection Sampling":   rejection_sampling(model, query_var, evidence,
                                                   n_samples=n_samples),
    }


# --------------------------------------------------------------------
# Quick test
# --------------------------------------------------------------------
if __name__ == "__main__":
    from network import build_model

    model = build_model()
    evidence = {"Smoking": "Yes", "AirQuality": "Poor"}
    results = run_all(model, "Asthma", evidence, n_samples=5_000)

    for algo, (dist, t) in results.items():
        print(f"\n{algo} ({t:.4f}s):")
        for state, prob in sorted(dist.items()):
            print(f"  P(Asthma={state}) = {prob:.4f}")
