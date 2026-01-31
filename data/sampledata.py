import pandas as pd
import numpy as np

# ----------------------------
# Sample data for esg_model1
# ----------------------------
np.random.seed(42)  # for reproducibility
rows = 50

df1 = pd.DataFrame({
    "Revenue": np.random.randint(1000, 100000, size=rows),
    "ProfitMargin": np.random.uniform(1, 50, size=rows),
    "MarketCap": np.random.randint(5000, 200000, size=rows),
    "CarbonEmissions": np.random.uniform(10, 1000, size=rows),
    "WaterUsage": np.random.uniform(100, 5000, size=rows),
    "EnergyConsumption": np.random.uniform(1000, 100000, size=rows),
})

df1.to_csv("sample_esg_data1.csv", index=False)
print("✅ sample_esg_data1.csv created!")

# ----------------------------
# Sample data for esg_model2
# ----------------------------
df2 = pd.DataFrame({
    "scl_environment_score": np.random.uniform(0, 100, size=rows),
    "scl_social_score": np.random.uniform(0, 100, size=rows),
    "scl_governance_score": np.random.uniform(0, 100, size=rows),
    "wght_environment_score": np.random.uniform(0, 1, size=rows),
    "wght_social_score": np.random.uniform(0, 1, size=rows),
    "wght_governance_score": np.random.uniform(0, 1, size=rows),
})

df2.to_csv("sample_esg_data2.csv", index=False)
print("✅ sample_esg_data2.csv created!")
