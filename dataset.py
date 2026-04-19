import pandas as pd
import numpy as np

np.random.seed(42)

N = 10000

def yes_no(p):
    return "Yes" if np.random.rand() < p else "No"

def air_quality():
    return np.random.choice(["Good", "Poor"], p=[0.6, 0.4])

def genetics():
    return np.random.choice(["Normal", "Risky"], p=[0.7, 0.3])

def smoking():
    return np.random.choice(["Yes", "No"], p=[0.35, 0.65])

data = []

for _ in range(N):

    g = genetics()
    aq = air_quality()
    sm = smoking()

    # Asthma (depends on Genetics + AirQuality)
    if g == "Risky":
        asthma_prob = 0.65
    else:
        asthma_prob = 0.2

    if aq == "Poor":
        asthma_prob += 0.1  # environmental bias

    asthma = yes_no(min(asthma_prob, 0.9))

    # Bronchitis (depends on Smoking)
    if sm == "Yes":
        bronchitis_prob = 0.6
    else:
        bronchitis_prob = 0.2

    bronchitis = yes_no(bronchitis_prob)

    # Dyspnea (depends on Asthma + AirQuality + Bronchitis)
    dyspnea_prob = 0.1

    if asthma == "Yes":
        dyspnea_prob += 0.4
    if aq == "Poor":
        dyspnea_prob += 0.2
    if bronchitis == "Yes":
        dyspnea_prob += 0.2

    dyspnea = yes_no(min(dyspnea_prob, 0.9))

    # Cough (depends on Bronchitis + Smoking)
    cough_prob = 0.1

    if bronchitis == "Yes":
        cough_prob += 0.6
    if sm == "Yes":
        cough_prob += 0.2

    cough = yes_no(min(cough_prob, 0.9))

    # --- Inject Noise (real-world randomness) ---
    # 5% label noise
    if np.random.rand() < 0.05:
        asthma = "No" if asthma == "Yes" else "Yes"
    if np.random.rand() < 0.05:
        bronchitis = "No" if bronchitis == "Yes" else "Yes"

    data.append([sm, aq, g, asthma, bronchitis, dyspnea, cough])

columns = ["Smoking", "AirQuality", "Genetics", "Asthma", "Bronchitis", "Dyspnea", "Cough"]

df = pd.DataFrame(data, columns=columns)

# Save to Excel (first sheet by default)
df.to_excel("synthetic_health_data.xlsx", index=False)

print("Dataset generated: synthetic_health_data.xlsx")