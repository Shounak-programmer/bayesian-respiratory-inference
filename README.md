# 🧠 Bayesian Network Inference Engine — Respiratory Disease Risk

> A probabilistic graphical model for clinical health-risk inference across respiratory diseases, built with **pgmpy** and Python.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pgmpy](https://img.shields.io/badge/pgmpy-0.1.25%2B-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen?style=for-the-badge)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Network Architecture](#network-architecture)
- [Project Structure](#project-structure)
- [Inference Algorithms](#inference-algorithms)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Results & Benchmarks](#results--benchmarks)
- [Team](#team)

---

## Overview

This project implements a **Bayesian Network (BN)** to model and infer health risks in the respiratory disease domain. Using a Directed Acyclic Graph (DAG), it encodes causal relationships between:

- **Risk Factors** — Smoking habits, Air Quality, Genetic predisposition
- **Underlying Conditions** — Asthma, Bronchitis
- **Observable Symptoms** — Dyspnea (shortness of breath), Cough

The system is built entirely on **probabilistic graphical model** principles — no black-box ML models. This ensures full explainability, a prerequisite for AI in medical diagnostics.

Key capabilities:
- 🔍 **Exact Inference** via Variable Elimination & Belief Propagation
- 🎲 **Approximate Inference** via Likelihood Weighting & Rejection Sampling
- 📊 **Data-driven CPT Learning** from synthetic patient records (BDeu prior / MLE)
- 💬 **Interactive CLI** for real-time diagnostic "what-if" queries
- 📈 **Automated Benchmarking** with convergence studies and publication-quality charts

---

## Network Architecture

```
  Smoking ──────────────────────────────────┐
     │                                      │
     ├──────────────┐                       ▼
     ▼              ▼               Bronchitis ──→ Cough
  Asthma ←── AirQuality ──────────────────┘  ↗
     │              │                         Smoking
     └──────┬───────┘
            ▼
         Dyspnea
```

### Formal DAG Edges

| Parent        | Child       | Causal Meaning                                    |
|---------------|-------------|---------------------------------------------------|
| `Genetics`    | `Asthma`    | Genetic risk elevates asthma likelihood           |
| `AirQuality`  | `Asthma`    | Poor air worsens asthma risk                      |
| `Smoking`     | `Asthma`    | Smoking is a compounding asthma risk factor       |
| `Smoking`     | `Bronchitis` | Primary bronchitis cause                         |
| `AirQuality`  | `Bronchitis` | Environmental pollutant contribution              |
| `Asthma`      | `Dyspnea`   | Asthma patients commonly experience breathlessness|
| `Bronchitis`  | `Dyspnea`   | Bronchitis directly causes dyspnea                |
| `AirQuality`  | `Dyspnea`   | Poor air independently worsens breathing          |
| `Asthma`      | `Cough`     | Asthma-induced coughing                           |
| `Bronchitis`  | `Cough`     | Bronchitis hallmark symptom                       |

---

## Project Structure

```
.
├── main.py                        # 🚀 Full pipeline runner (build → benchmark → charts)
├── bayesian_engine.py             # 💬 Standalone interactive CLI inference tool
├── dataset.py                     # 🗄️  Synthetic patient data generator (10,000 records)
├── check_data.py                  # 🔍 Dataset validation utility
├── requirements.txt               # 📦 Python dependencies
├── synthetic_health_data.xlsx     # 📊 Generated patient dataset
│
├── src/
│   ├── __init__.py
│   ├── network.py                 # 🕸️  DAG construction & CPD definitions
│   ├── inference.py               # 🧮 Inference algorithm wrappers
│   └── benchmark.py               # ⚡ Benchmarking suite & chart generation
│
└── outputs/
    ├── network_structure.png      # DAG visualization
    ├── accuracy_comparison.png    # Algorithm accuracy chart
    ├── speed_comparison.png       # Runtime comparison chart
    ├── convergence_study.png      # Likelihood Weighting convergence plot
    └── results_table.png          # Full results summary table
```

---

## Inference Algorithms

The engine evaluates four inference methods and compares their accuracy and speed:

| Algorithm             | Type        | Accuracy | Speed     | Notes                                   |
|-----------------------|-------------|----------|-----------|-----------------------------------------|
| Variable Elimination  | Exact       | ✅ Perfect | Fast      | Ground-truth reference                  |
| Belief Propagation    | Exact       | ✅ Perfect | Fast      | Message-passing on junction tree        |
| Likelihood Weighting  | Approximate | 🟡 ~0.002 MAE | Medium | Converges at ~10K–25K samples (1/√n)  |
| Rejection Sampling    | Approximate | 🔴 Higher error | Slow | Baseline; inefficient for rare evidence |

---

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/bayesian-respiratory-inference.git
cd bayesian-respiratory-inference

# 2. Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt
```

### Generate the Dataset

If `synthetic_health_data.xlsx` is not present, generate it first:

```bash
python dataset.py
# Output: synthetic_health_data.xlsx (10,000 patient records)
```

---

## Usage

### 🚀 Full Pipeline (Recommended)

Runs the complete pipeline: model building → Markov blanket analysis → demo query → benchmarking → chart generation.

```bash
python main.py
```

**Output:**
```
+----------------------------------------------------------+
|   Bayesian Network Inference - Respiratory Disease       |
|   4 Algorithms - 5 Scenarios - Convergence Study         |
+----------------------------------------------------------+
> Using custom dataset: synthetic_health_data.xlsx
> Step 2: Markov Blankets
  MB(AirQuality  ) = ['Asthma', 'Bronchitis', 'Cough', 'Dyspnea', 'Genetics', 'Smoking']
  ...
> Step 3: Demo query - P(Asthma | Smoking=Yes, AirQuality=Poor)
  Variable Elimination       P(Asthma=Yes)=0.6831  [0.0021s]
  Belief Propagation         P(Asthma=Yes)=0.6831  [0.0019s]
  Likelihood Weighting       P(Asthma=Yes)=0.6814  [0.4823s]
  Rejection Sampling         P(Asthma=Yes)=0.6792  [1.2341s]
...
[OK]  Pipeline complete.  Charts saved to outputs/
```

### 💬 Interactive Diagnostic CLI

Runs a conversational diagnostic tool — enter a patient profile and get real-time risk probabilities.

```bash
python bayesian_engine.py
```

**Example session:**
```
--- Bayesian Health Risk Engine ---
Type 'exit' at any prompt to quit.

Enter patient profile:
  Smoking (Yes/No): Yes
  AirQuality (Good/Poor): Poor
  Genetics (Normal/Risky): Risky
  Bronchitis (Yes/No): No

📊 Risk Probabilities:
  Asthma  : 78.43%
  Cough   : 52.17%
  Dyspnea : 61.89%
```

### Clinical Reasoning Queries

The engine supports four types of medical inference:

```python
from src.network import build_model_from_data
from src.inference import run_all

model = build_model_from_data("synthetic_health_data.xlsx")

# Predictive: Cause → Effect
results = run_all(model, "Asthma", {"Smoking": "Yes", "AirQuality": "Poor"})

# Diagnostic: Effect → Cause (Abductive)
results = run_all(model, "Genetics", {"Asthma": "Yes", "Dyspnea": "Yes"})

# Intercausal (Explaining Away)
results = run_all(model, "Genetics", {"Asthma": "Yes", "Smoking": "Yes"})
```

---

## Results & Benchmarks

### Sample Output Charts

| Chart | Description |
|-------|-------------|
| `outputs/network_structure.png` | Hierarchical DAG visualization |
| `outputs/accuracy_comparison.png` | MAE across algorithms & scenarios |
| `outputs/speed_comparison.png` | Inference time comparison |
| `outputs/convergence_study.png` | Likelihood Weighting convergence vs. sample size |
| `outputs/results_table.png` | Full cross-tabulated results |

### Key Findings

- **Exact methods** (VE, BP) yield identical posterior probabilities and run in milliseconds on this 7-node network.
- **Likelihood Weighting** achieves MAE ≈ 0.002 at 10,000 samples (synthetically generated), consistent with the theoretical **1/√n** convergence bound.
- **Explaining Away**: When `Asthma=Yes` is observed alongside `Smoking=Yes`, the inferred probability of `Genetics=Risky` drops — a textbook intercausal interaction correctly captured by the BN.
- **High-risk scenario**: `Asthma=Yes` + `Bronchitis=Yes` → `P(Dyspnea=Yes) > 66%`

---

## Medical Reasoning Scenarios Tested

| # | Scenario Type | Evidence | Query |
|---|---------------|----------|-------|
| 1 | Predictive    | `Smoking=Yes, AirQuality=Poor` | `P(Asthma)` |
| 2 | Diagnostic    | `Cough=Yes, Dyspnea=Yes` | `P(Smoking)` |
| 3 | Intercausal   | `Asthma=Yes, Smoking=Yes` | `P(Genetics=Risky)` |
| 4 | Multi-evidence | `Genetics=Risky, AirQuality=Poor, Smoking=Yes` | `P(Asthma)` |
| 5 | Near-certain  | `Asthma=Yes, Bronchitis=Yes` | `P(Dyspnea)` |

---

## Team

This project was developed by:

| Name                | Roll No. |
|---------------------|----------|
| Shounak Chatterjee  | 103      |
| Sumit Patra         | 061      |
| Khairun Khatun      | 089      |
| Shristi Pal         | 069      |

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<p align="center">
  Built with ❤️ using <a href="https://pgmpy.org/">pgmpy</a> · Python · NetworkX · Matplotlib
</p>
