import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os
import sys

# ----------------------------
# Setup paths
# ----------------------------
base_path = os.path.dirname(os.path.abspath(__file__))
data_path = os.path.join(base_path, "..", "data")
models_path = os.path.join(base_path, "..", "models")

os.makedirs(models_path, exist_ok=True)

# ----------------------------
# Helper function to train & save model
# ----------------------------
def train_and_save_model(X, y, model_name):
    """
    Train a RandomForest model, print metrics, and save it.
    """
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    print(f"\n--- {model_name} ---")
    print("MAE:", mean_absolute_error(y_test, y_pred))
    print("R²:", r2_score(y_test, y_pred))

    save_path = os.path.join(models_path, f"{model_name}.pkl")
    joblib.dump(model, save_path)
    print(f"✅ Model saved to {save_path}")


# ----------------------------
# Train Model A (CSV 1)
# ----------------------------
csv1_path = os.path.join(data_path, "esg_data1.csv")

if os.path.exists(csv1_path):
    df1 = pd.read_csv(csv1_path)

    required_cols1 = [
        "Revenue", "ProfitMargin", "MarketCap",
        "CarbonEmissions", "WaterUsage", "EnergyConsumption"
    ]

    if all(col in df1.columns for col in required_cols1 + ["ESG_Overall"]):
        X1 = df1[required_cols1]
        y1 = df1["ESG_Overall"]
        train_and_save_model(X1, y1, "esg_model1")
    else:
        print("❌ Missing required columns in esg_data1.csv")
else:
    print("⚠️ esg_data1.csv not found in /data")


# ----------------------------
# Train Model B (CSV 2)
# ----------------------------
csv2_path = os.path.join(data_path, "esg_data2.csv")

if os.path.exists(csv2_path):
    df2 = pd.read_csv(csv2_path)

    required_cols2 = [
        "scl_environment_score", "scl_social_score", "scl_governance_score",
        "wght_environment_score", "wght_social_score", "wght_governance_score"
    ]

    if all(col in df2.columns for col in required_cols2 + ["total_esg_score"]):
        X2 = df2[required_cols2]
        y2 = df2["total_esg_score"]
        train_and_save_model(X2, y2, "esg_model2")
    else:
        print("❌ Missing required columns in esg_data2.csv")
else:
    print("⚠️ esg_data2.csv not found in /data")

print("\n🎯 Training complete!")
