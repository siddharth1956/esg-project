import pandas as pd
import os

def load_and_merge_data():
    base_path = os.path.join(os.path.dirname(__file__), "..", "data")

    df1 = pd.read_csv(os.path.join(base_path, "esg_data1.csv"))
    df2 = pd.read_csv(os.path.join(base_path, "esg_data2.csv"))

    df = pd.concat([df1, df2], ignore_index=True)

    # Basic cleaning
    if "ESG_Score" in df.columns:
        df = df.dropna(subset=["ESG_Score"])
    df = df.fillna(0)
    print("Columns available:", df.columns.tolist())

    return df
