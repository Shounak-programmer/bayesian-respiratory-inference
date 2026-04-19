# Bayesian Network Inference: Respiratory Disease Domain

The project has been successfully modularised and implemented with four inference algorithms (Variable Elimination, Belief Propagation, Likelihood Weighting, and Rejection Sampling). The pipeline executes a full medical reasoning benchmark across five scenarios and generates professional, high-fidelity visualizations.

## 🏗️ Project Architecture

The codebase is structured as a production-quality Python package:

* [network.py](file:///d:/Programs/Projects/AI_Project_Bayseian/src/network.py)
* [inference.py](file:///d:/Programs/Projects/AI_Project_Bayseian/src/inference.py)
* [benchmark.py](file:///d:/Programs/Projects/AI_Project_Bayseian/src/benchmark.py)
* [main.py](file:///d:/Programs/Projects/AI_Project_Bayseian/main.py)

## 📊 Bayesian Network Model

The network models a respiratory disease domain with roots in environmental and genetic factors:

!\[Network Structure](file:///d:/Programs/Projects/AI\_Project\_Bayseian/outputs/network\_structure.png)

## 📈 Inference Results

The following table summarizes the performance and accuracy of the four algorithms across clinical reasoning scenarios:

!\[Results Table](file:///d:/Programs/Projects/AI\_Project\_Bayseian/outputs/results\_table.png)

### Key Observations:

1. **Accuracy (MAE):** Variable Elimination and Belief Propagation provide exact ground truth. Likelihood Weighting (LW) achieves high accuracy (\~0.002 MAE) even with modest sample sizes.
2. **Inference Speed:** Exact algorithms are nearly instantaneous on this sparse 7-node graph. Rejection Sampling is significantly slower as it discards samples inconsistent with evidence.
3. **Convergence:** The study shows that LW error diminishes reliably as sample count increases, following the predicted $1/\\sqrt{n}$ curve.

!\[Convergence Study](file:///d:/Programs/Projects/AI\_Project\_Bayseian/outputs/convergence\_study.png)

## 🎨 Visualization Gallery

````carousel
!\[Inference Accuracy](file:///d:/Programs/Projects/AI\_Project\_Bayseian/outputs/accuracy\_comparison.png)
<!-- slide -->
!\[Execution Speed](file:///d:/Programs/Projects/AI\_Project\_Bayseian/outputs/speed\_comparison.png)
````

## 🚀 How to Run

Ensure dependencies are installed:

```bash
py -m pip install -r requirements.txt
```

Execute the full pipeline:

```bash
py main.py
```

All charts and tables are automatically updated in the `outputs/` directory.

