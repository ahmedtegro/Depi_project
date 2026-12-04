# Renewable Energy Daily Production ML

## Run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies: `py -m pip install -r requirements.txt`
4. Run the pipeline: `py train_model.py`
5. To review the steps interactively, open `renewable_machine_learning.ipynb` in Jupyter and run all cells.

## Files
- `renewable_daily.csv`: daily production and weather summary data.
- `train_model.py`: reproducible training, validation-based model selection, and final evaluation.
- `renewable_machine_learning.ipynb`: executed notebook with outputs.
- `requirements.txt`: Python dependencies.
- `model_comparison.csv`: validation scores for five algorithms.
- `metrics.csv`: final holdout metrics for the baselines and selected model.
- `test_predictions.csv`: actual and predicted energy for each final test date.
- `feature_importance.csv`: permutation importance for the selected model.

## Evaluation design
The target is `total_kwh`. Dates are sorted and split chronologically. The newest 20% are held back for one final test. Within the older 80%, the newest 20% are used for validation to select among Linear Regression, Decision Tree, Random Forest, Extra Trees, and Hist Gradient Boosting. The winning algorithm is retrained on all pre-test dates before final scoring. Mean and monthly seasonal baselines provide reference points. MAE and RMSE are errors in kWh, so lower is better; higher R² is better.

## Current result
Extra Trees had the lowest validation MAE (5.503 kWh), so it was selected. On the untouched final test period (2021-07-04 to 2022-08-30), it achieved MAE 6.715 kWh, RMSE 11.487 kWh, and R² 0.909. The monthly seasonal baseline achieved MAE 22.663 kWh, RMSE 28.382 kWh, and R² 0.443. These results describe this chronological holdout only; they do not guarantee future performance.

## Scope note
The model uses daily weather averages from the same date. This is an estimate once those daily weather summaries are known, not a forecast made before the day starts. A day-ahead forecast requires weather forecasts available at prediction time or a design using only earlier dates.
