# Project Report: Bayesian Network Inference Engine for Respiratory Diseases

## 1\. Project Overview

This project focuses on the design, implementation, and benchmarking of a **Bayesian Network** to model and infer health risks within the respiratory disease domain. The system uses a Directed Acyclic Graph (DAG) to map out causal links between lifestyle/environmental factors (Smoking, Air Quality), genetic predispositions, and clinical outcomes (Asthma, Bronchitis, Dyspnea, and Cough).

By adhering strictly to probabilistic graphical models (eliminating any disjointed machine learning models like Random Forest), the architecture accurately represents the uncertainties and cascading correlations native to medical diagnostics.

## 2\. Team Members

This project was collaboratively developed by the following members:

* **Shounak Chatterjee** (Roll: 103)
* **Sumit Patra**      (Roll: 061)
* **Khairun Khatun**   (Roll: 089)
* **Shristi Pal**      (Roll: 069)

\---

## 3\. Architecture \& Domain Model

### 3.1 Network Structure

The Bayesian Network consists of 7 clinically meaningful nodes, divided into three hierarchical layers:

* **Root Nodes (Risk Factors):**

  * `Smoking` (Yes / No)
  * `AirQuality` (Poor / Good)
  * `Genetics` (Risky / Normal)
* **Hidden Nodes (Underlying Conditions):**

  * `Asthma` (Determined by Smoking, Air Quality, and Genetics)
  * `Bronchitis` (Determined by Smoking and Air Quality)
* **Leaf Nodes (Observable Symptoms):**

  * `Dyspnea` (Shortness of breath; determined by Asthma, Bronchitis, and Air Quality)
  * `Cough` (Determined by Asthma and Bronchitis)

### 3.2 Data Engineering

* **Synthetic Generation (`dataset.py`)**: To bootstrap learning, we generate a dataset of 10,000 synthetic patient profiles (`synthetic\_health\_data.xlsx`). This incorporates realistic statistical correlations (e.g., poor air quality directly increases asthma and dyspnea risks) and injects noise to simulate real-world data imperfections.
* **Parameter Learning**: The Conditional Probability Tables (CPTs) are trained directly from our dataset using Bayesian Estimators with Laplace Smoothing (BDeu prior). This dynamically prevents zero-probability assignments from sparse configurations.

\---

## 4\. Implementation Details

We architected the codebase into a modular, production-ready pipeline utilizing `pgmpy` as the mathematical engine.

* **`src/network.py`**: Handles the explicit construction of the DAG layout, ensuring relationships like `Bronchitis -> Dyspnea` are strictly encoded.
* **`src/inference.py`**: Wraps the inference engine to securely compute probability posteriors.
* **`bayesian\_engine.py`**: Operates as a standalone CLI application. It allows interactive, user-driven "what-if" diagnostic queries directly against the learned model.
* **`main.py` \& `src/benchmark.py`**: Executes the evaluation benchmark suite layout and generates diagnostic visualizations using a custom-built hierarchical rendering to completely remove DAG overlaps.

### 4.1 Inference Algorithms Investigated

The engine operates across four sophisticated inference protocols:

1. **Variable Elimination**: An exact inference technique computationally tracing conditional eliminations. Serves as ground truth.
2. **Belief Propagation**: Exact inference via message passing across junction trees.
3. **Likelihood Weighting**: Approximate statistical method (importance sampling) fixing evidence events.
4. **Rejection Sampling**: A raw approximate forward-sampling approach serving as a lower-bound baseline.

\---

## 5\. Medical Reasoning Scenarios

To validate the reliability of the system, we tested it across multifaceted clinical reasoning challenges:

* **Predictive (Cause → Effect)**: e.g., Probability of Asthma given a patient smokes and lives in poor air quality.
* **Diagnostic (Effect → Cause)**: e.g., Predicting if a patient smokes given they show signs of coughing and dyspnea.
* **Intercausal (Explaining Away)**: Observing how knowing one cause reduces the probability of another (e.g., Asthma is known; finding the subject smokes reduces the likelihood of risky genetics).
* **Multi-evidence**: Integrating multiple symptoms or mitigating data points to render a unified risk profile.

\---

## 6\. Results and Convergence

1. **Accuracy (MAE)**: Variable Elimination and Belief Propagation provided exact probabilities computationally quickly for our 7-node network.
2. **Approximation Efficacy**: Convergence studies demonstrated that Likelihood Weighting reached high accuracy (Error ≈ 0.002) with 10,000 to 25,000 sample allocations, strictly adhering to the $1/\\sqrt{n}$ theoretical convergence limits.
3. **Clinical Output**: The engine successfully handles edge cases. Updating the edge structures (e.g., confirming Bronchitis causes Dyspnea) directly cascaded into structurally sound Conditional Probability Tables, producing intuitive results (e.g., `Asthma=Yes` + `Bronchitis=Yes` -> `Dyspnea=Yes` leaps to >66%).

## 7\. Conclusion

By pruning disjointed models and focusing absolutely on Bayesian mechanics, the project resulted in a transparent, probabilistically robust inference engine. It seamlessly scales with custom datasets and maintains explainability—the gold standard required for AI deployment in medical and diagnostic domains.

