from __future__ import annotations

import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split


class InventoryForecaster:
    """Train and evaluate inventory demand forecasting models."""

    def __init__(self, model_path: str) -> None:
        self.model_path = model_path
        self.model = None
        self.model_name = ""

    def prepare_data(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        data = df.copy()
        required_columns = ["Stock_Entry_Date", "Monthly_Sales", "Quantity", "Purchase_Price", "Selling_Price"]
        missing_cols = [col for col in required_columns if col not in data.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns for forecasting: {', '.join(missing_cols)}")

        data["Stock_Entry_Date"] = pd.to_datetime(data["Stock_Entry_Date"], errors="coerce")
        data = data.sort_values("Stock_Entry_Date")
        data["Lag_1"] = data["Monthly_Sales"].shift(1)
        data["Lag_2"] = data["Monthly_Sales"].shift(2)
        data["Rolling_Mean"] = data["Monthly_Sales"].rolling(3).mean().shift(1)
        data = data.dropna()

        if data.empty:
            raise ValueError("Not enough historical stock data to prepare forecasting features.")

        features = ["Lag_1", "Lag_2", "Rolling_Mean", "Quantity", "Purchase_Price", "Selling_Price"]
        X = data[features]
        y = data["Monthly_Sales"]
        return X, y

    def train(self, df: pd.DataFrame) -> dict[str, float]:
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        X, y = self.prepare_data(df)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        if X_train.empty or X_test.empty:
            raise ValueError("Insufficient data available for forecasting model training.")

        models = {
            "Linear Regression": LinearRegression(),
            "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
        }
        metrics = {}
        best_model = None
        best_name = ""
        best_score = float("inf")
        for name, model in models.items():
            model.fit(X_train, y_train)
            predictions = model.predict(X_test)
            mae = mean_absolute_error(y_test, predictions)
            rmse = mean_squared_error(y_test, predictions)
            metrics[name] = {"mae": mae, "rmse": rmse}
            if mae < best_score:
                best_score = mae
                best_name = name
                best_model = model

        self.model = best_model
        self.model_name = best_name
        joblib.dump(self.model, self.model_path)
        return metrics

    def load(self) -> None:
        if not os.path.exists(self.model_path):
            raise FileNotFoundError("Forecast model not found. Please train the model first.")
        self.model = joblib.load(self.model_path)

    def predict(self, df: pd.DataFrame, horizon_days: int) -> pd.DataFrame:
        if self.model is None:
            self.load()

        sorted_df = df.sort_values("Stock_Entry_Date")
        if sorted_df.empty:
            raise ValueError("Inventory data is empty. Cannot generate forecast.")

        if len(sorted_df) < 3:
            raise ValueError("At least 3 historical records are required to generate a forecast.")

        history = sorted_df["Monthly_Sales"].tail(3).tolist()
        latest = sorted_df.iloc[-1]
        feature_columns = ["Lag_1", "Lag_2", "Rolling_Mean", "Quantity", "Purchase_Price", "Selling_Price"]
        predictions = []

        for _ in range(horizon_days):
            feature_values = {
                "Lag_1": history[-1],
                "Lag_2": history[-2],
                "Rolling_Mean": float(sum(history[-3:]) / 3),
                "Quantity": latest["Quantity"],
                "Purchase_Price": latest["Purchase_Price"],
                "Selling_Price": latest["Selling_Price"],
            }
            predicted_value = self.model.predict(pd.DataFrame([feature_values], columns=feature_columns))[0]
            future_monthly_sales = max(1.0, float(predicted_value))
            predictions.append(future_monthly_sales)
            history.append(future_monthly_sales)

        forecast_df = pd.DataFrame(
            {
                "Date": pd.date_range(start=pd.Timestamp.today(), periods=horizon_days, freq="D"),
                "Predicted_Quantity": predictions,
            }
        )
        return forecast_df
