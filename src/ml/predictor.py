"""A small empirical regression model for benchmark runtime observations."""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

def _features(input_sizes):
    x = np.asarray(input_sizes, dtype=float)
    return np.column_stack([x, np.log2(np.maximum(x, 1)), x * np.log2(np.maximum(x, 1))])

def train_runtime_predictor(benchmark_df):
    x = _features(benchmark_df["input_size"].values)
    y = benchmark_df["mean_time_ms"].values.astype(float)
    model = RandomForestRegressor(n_estimators=150, random_state=42, max_depth=5)
    # Keep a small dataset usable; evaluate on held-out observations only when possible.
    if len(y) >= 5:
        x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.25, random_state=42)
        model.fit(x_train, y_train)
        score = float(r2_score(y_test, model.predict(x_test))) if len(y_test) > 1 else None
    else:
        model.fit(x, y)
        score = None
    return model, {"r2": score}

def predict_runtime(model, input_size):
    features = _features([input_size])
    return max(0.0, float(model.predict(features)[0]))
