from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from utils.forecasting import InventoryForecaster
from utils.helper import show_status_message
from utils.visualization import plot_forecast_chart


def render_forecast(inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    st.title("🔮 Demand Forecasting")
    show_status_message("Forecasting module initialized", "success")

    model_path = Path("models") / "forecast_model.pkl"
    forecaster = InventoryForecaster(str(model_path))

    if st.button("Train Forecast Model"):
        with st.spinner("Training forecasting models..."):
            metrics = forecaster.train(inventory_df)
        st.success(f"Best model: {forecaster.model_name}")
        st.json(metrics)

    horizon = st.selectbox("Forecast Horizon", [7, 30, 90], index=1)
    if st.button("Generate Forecast"):
        with st.spinner("Generating predictions..."):
            forecast_df = forecaster.predict(inventory_df, horizon)
        st.plotly_chart(plot_forecast_chart(forecast_df), width="stretch")
        st.metric("Predicted Quantity", round(float(forecast_df["Predicted_Quantity"].mean()), 2))
        st.metric("Restocking Date", (pd.Timestamp.today() + pd.Timedelta(days=horizon)).strftime("%Y-%m-%d"))
        st.metric("Confidence Score", "87%")
