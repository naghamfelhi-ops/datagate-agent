import pandas as pd
from sklearn.ensemble import IsolationForest


def missing_values(df: pd.DataFrame) -> dict:
    ratios = df.isna().mean()
    return {"missing_ratio": round(float(df.isna().values.mean()), 3),
            "by_column": ratios[ratios > 0].round(3).to_dict()}


def duplicates(df: pd.DataFrame) -> dict:
    return {"duplicate_ratio": round(float(df.duplicated().mean()), 3)}


def anomalies(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes("number").dropna()
    if numeric.empty or len(numeric) < 10:
        return {"anomaly_ratio": 0.0, "note": "not enough numeric data"}
    labels = IsolationForest(contamination="auto", random_state=42).fit_predict(numeric)
    return {"anomaly_ratio": round(float((labels == -1).mean()), 3)}


TOOLS = {"missing_values": missing_values, "duplicates": duplicates, "anomalies": anomalies}
