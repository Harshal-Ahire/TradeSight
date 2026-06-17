import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# contamination = expected proportion of anomalies
# 0.05 matched what we injected in mock data (5%)
# in production you'd tune this or make it dynamic
CONTAMINATION = 0.05
RANDOM_STATE = 42


def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Takes a DataFrame of trades for a single day and returns
    the same DataFrame with two new columns:
        - anomaly_score: raw score from IsolationForest (lower = more anomalous)
        - is_anomaly: bool flag

    Features used:
        - slippage_bps
        - total_cost
        - quantity (trade size)

    Tried adding notional_value too but it was too correlated with quantity
    and didn't help. Kept it simple.
    """
    if df.empty:
        return df

    feature_cols = ["slippage_bps", "total_cost", "quantity"]

    # sanity check — these should always be present from tca_queries.py
    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns for anomaly detection: {missing}")

    X = df[feature_cols].copy()

    # fill any NaNs — shouldn't happen with clean data but just in case
    X = X.fillna(X.median())

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        n_estimators=200,
        contamination=CONTAMINATION,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(X_scaled)

    # sklearn returns -1 for outliers, 1 for inliers
    preds = model.predict(X_scaled)
    scores = model.decision_function(X_scaled)  # lower = more anomalous

    result = df.copy()
    result["anomaly_score"] = np.round(scores, 6)
    result["is_anomaly"] = preds == -1

    num_flagged = result["is_anomaly"].sum()
    print(f"Anomaly detection: flagged {num_flagged} / {len(result)} trades")

    return result


def get_flagged_trades(df: pd.DataFrame) -> pd.DataFrame:
    """Return only anomalous trades, sorted by how extreme they are."""
    if "is_anomaly" not in df.columns:
        raise ValueError("Run detect_anomalies() first.")
    flagged = df[df["is_anomaly"]].sort_values("anomaly_score")
    return flagged.reset_index(drop=True)