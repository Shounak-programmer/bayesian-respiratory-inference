import pandas as pd
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.estimators import BayesianEstimator
from pgmpy.inference import VariableElimination

# -----------------------
# 1. Load Data
# -----------------------
df = pd.read_excel("synthetic_health_data.xlsx")

# -----------------------
# 2. Define DAG
# -----------------------
model = DiscreteBayesianNetwork([
    ("Genetics", "Asthma"),
    ("AirQuality", "Asthma"),
    ("Smoking", "Bronchitis"),
    ("Bronchitis", "Cough"),
    ("Smoking", "Cough"),
    ("Asthma", "Dyspnea"),
    ("Bronchitis", "Dyspnea"),   # ← added: Bronchitis also causes Dyspnea
    ("AirQuality", "Dyspnea")
])

# -----------------------
# 3. Fit Model with Laplace Smoothing
#    (BayesianEstimator avoids zero-probability CPTs from sparse data)
# -----------------------
model.fit(
    df,
    estimator=BayesianEstimator,
    prior_type="BDeu",
    equivalent_sample_size=5      # small ESS = weak prior, data dominates
)
print("[OK] CPTs learned with BDeu prior (Laplace smoothing applied).")

# -----------------------
# 4. Validate Model Structure
# -----------------------
assert model.check_model(), "DAG structure is invalid!"
print("[OK] Model structure validated.")

# -----------------------
# 5. Inference Engine
# -----------------------
infer = VariableElimination(model)

# -----------------------
# 6. Helper: clean probability extraction
# -----------------------
def get_prob(query_result, variable: str, value: str) -> float:
    """Extract P(variable=value) from a pgmpy DiscreteFactor."""
    factor = query_result
    state_names = factor.state_names[variable]
    idx = state_names.index(value)
    return round(float(factor.values[idx]), 4)

def print_prob(label: str, query_result, variable: str, value: str):
    p = get_prob(query_result, variable, value)
    print(f"  {label}: P({variable}={value}) = {p:.2%}")

# -----------------------
# 7. Sanity Queries
# -----------------------
print("\n--- Sanity Checks ---")

r = infer.query(["Asthma"], evidence={"Genetics": "Risky"})
print_prob("Genetics=Risky → Asthma", r, "Asthma", "Yes")

r = infer.query(["Cough"], evidence={"Smoking": "Yes"})
print_prob("Smoking=Yes → Cough", r, "Cough", "Yes")

r = infer.query(["Dyspnea"], evidence={"AirQuality": "Poor"})
print_prob("AirQuality=Poor → Dyspnea", r, "Dyspnea", "Yes")

# -----------------------
# 8. Advanced Queries
# -----------------------
print("\n--- Advanced Queries ---")

r = infer.query(["Asthma"], evidence={"Smoking": "Yes", "AirQuality": "Poor", "Genetics": "Risky"})
print_prob("All risk factors → Asthma", r, "Asthma", "Yes")

# Note: Smoking→Asthma is indirect (via AirQuality/Genetics paths only in this DAG).
# Smoking contributes here through its marginal correlation captured in the CPT.
r = infer.query(["Genetics"], evidence={"Asthma": "Yes"})
print_prob("Reverse: Asthma=Yes → Genetics=Risky", r, "Genetics", "Risky")

r = infer.query(["Cough"], evidence={"Smoking": "Yes", "Bronchitis": "Yes"})
print_prob("Smoking+Bronchitis → Cough", r, "Cough", "Yes")

r = infer.query(["Dyspnea"], evidence={"Asthma": "Yes", "Bronchitis": "Yes"})
print_prob("Asthma+Bronchitis → Dyspnea", r, "Dyspnea", "Yes")

# -----------------------
# 9. Interactive Query System
# -----------------------
VALID = {
    "Smoking":    ["Yes", "No"],
    "AirQuality": ["Good", "Poor"],
    "Genetics":   ["Normal", "Risky"],
    "Bronchitis": ["Yes", "No"],
}

def prompt(field: str) -> str | None:
    """Prompt for one field; return None if user types 'exit'."""
    options = "/".join(VALID[field])
    val = input(f"  {field} ({options}): ").strip()
    return None if val.lower() == "exit" else val

def query_system():
    print("\n--- Bayesian Health Risk Engine ---")
    print("Type 'exit' at any prompt to quit.\n")

    while True:
        print("Enter patient profile:")
        inputs = {}
        skip = False

        for field in VALID:
            val = prompt(field)
            if val is None:          # user typed exit
                skip = True
                break
            if val not in VALID[field]:
                print(f"  [!] Invalid value for {field}. Try again.\n")
                skip = True
                break
            inputs[field] = val

        if skip and inputs.get("Smoking", "").lower() != "exit":
            # Mid-loop invalid input → restart loop
            if all(f in inputs for f in VALID):
                pass  # shouldn't happen, but guard
            continue

        if not inputs or len(inputs) < len(VALID):
            # User exited mid-way
            print("Goodbye.")
            break

        try:
            results = {
                "Asthma":   infer.query(["Asthma"],   evidence=inputs),
                "Cough":    infer.query(["Cough"],     evidence={k: v for k, v in inputs.items() if k in ["Smoking", "Bronchitis"]}),
                "Dyspnea":  infer.query(["Dyspnea"],  evidence={k: v for k, v in inputs.items() if k in ["AirQuality", "Bronchitis"]}),
            }

            print("\n📊 Risk Probabilities:")
            print(f"  Asthma  : {get_prob(results['Asthma'],  'Asthma',  'Yes'):.2%}")
            print(f"  Cough   : {get_prob(results['Cough'],   'Cough',   'Yes'):.2%}")
            print(f"  Dyspnea : {get_prob(results['Dyspnea'],'Dyspnea', 'Yes'):.2%}")

        except Exception as e:
            print(f"  [Error] Inference failed: {e}")

        print()

# -----------------------
# 10. Run
# -----------------------
if __name__ == "__main__":
    query_system()