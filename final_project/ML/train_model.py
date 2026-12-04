from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor, ExtraTreesRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor
from sklearn.inspection import permutation_importance

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "renewable_daily.csv"
FEATURES = ["avg_ghi", "avg_temp", "avg_humidity", "avg_wind", "avg_clouds", "month_sin", "month_cos"]
TARGET = "total_kwh"


def metrics(actual, predicted):
    return {"MAE_kWh": mean_absolute_error(actual, predicted),
            "RMSE_kWh": mean_squared_error(actual, predicted) ** 0.5,
            "R2": r2_score(actual, predicted)}


def main():
    data = pd.read_csv(DATA_PATH, parse_dates=["date"])
    data = data.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    data["month_sin"] = np.sin(2 * np.pi * data["month"] / 12)
    data["month_cos"] = np.cos(2 * np.pi * data["month"] / 12)
    data = data.dropna(subset=FEATURES + [TARGET]).copy()

    # Hold back the newest 20% for one final evaluation.
    test_start = int(len(data) * 0.8)
    trainval, test = data.iloc[:test_start], data.iloc[test_start:]
    # Select the model on a validation slice that comes after the fitting slice.
    fit_end = int(len(trainval) * 0.8)
    fit_data, valid = trainval.iloc[:fit_end], trainval.iloc[fit_end:]
    X_fit, y_fit = fit_data[FEATURES], fit_data[TARGET]
    X_valid, y_valid = valid[FEATURES], valid[TARGET]
    X_train, y_train = trainval[FEATURES], trainval[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]

    candidates = {
        "Linear regression": make_pipeline(StandardScaler(), LinearRegression()),
        "Decision tree": DecisionTreeRegressor(max_depth=8, min_samples_leaf=10, random_state=42),
        "Random forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1),
        "Extra trees": ExtraTreesRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1),
        "Hist gradient boosting": HistGradientBoostingRegressor(max_iter=200, learning_rate=0.08, l2_regularization=1.0, random_state=42),
    }
    comparison_rows = []
    for name, candidate in candidates.items():
        candidate.fit(X_fit, y_fit)
        comparison_rows.append({"model": name, **metrics(y_valid, candidate.predict(X_valid))})
    comparison = pd.DataFrame(comparison_rows).sort_values("MAE_kWh").reset_index(drop=True)
    best_name = comparison.loc[0, "model"]

    # Refit the validation winner on all pre-test dates before final evaluation.
    best_model = candidates[best_name]
    best_model.fit(X_train, y_train)
    mean_baseline = DummyRegressor(strategy="mean").fit(X_train, y_train)
    monthly_means = trainval.groupby("month")[TARGET].mean()
    seasonal_pred = test["month"].map(monthly_means).fillna(y_train.mean()).to_numpy()
    best_pred = best_model.predict(X_test)
    final_results = pd.DataFrame([
        {"model": "Mean baseline", **metrics(y_test, mean_baseline.predict(X_test))},
        {"model": "Monthly seasonal baseline", **metrics(y_test, seasonal_pred)},
        {"model": best_name + " (selected on validation)", **metrics(y_test, best_pred)},
    ])
    predictions = pd.DataFrame({"date": test["date"].to_numpy(), "actual_kwh": y_test.to_numpy(), "predicted_kwh": best_pred})
    predictions["absolute_error_kwh"] = (predictions.actual_kwh - predictions.predicted_kwh).abs()
    perm = permutation_importance(best_model, X_test, y_test, scoring="neg_mean_absolute_error", n_repeats=10, random_state=42, n_jobs=1)
    importance = pd.DataFrame({"feature": FEATURES, "importance": perm.importances_mean}).sort_values("importance", ascending=False)

    comparison.to_csv(BASE_DIR / "model_comparison.csv", index=False)
    final_results.to_csv(BASE_DIR / "metrics.csv", index=False)
    predictions.to_csv(BASE_DIR / "test_predictions.csv", index=False)
    importance.to_csv(BASE_DIR / "feature_importance.csv", index=False)
    print("Model selection validation range:", valid.date.min().date(), "to", valid.date.max().date())
    print("Final test range:              ", test.date.min().date(), "to", test.date.max().date())
    print("\nValidation comparison (best model selected by lowest MAE):")
    print(comparison.round(3).to_string(index=False))
    print("\nFinal held-out test metrics:")
    print(final_results.round(3).to_string(index=False))
    print("\nSaved model_comparison.csv, metrics.csv, test_predictions.csv, feature_importance.csv")


if __name__ == "__main__":
    main()

