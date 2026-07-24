from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
import streamlit as st

from utils.helper import create_download_link, format_currency, show_status_message
from utils.recommendation import generate_recommendations
from utils.report import create_pdf_report


def render_reports(inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    st.title("🧾 Reports & Exports")
    show_status_message("Export features ready", "success")

    recommendations = generate_recommendations(inventory_df)
    low_stock = inventory_df[inventory_df["Quantity"] <= inventory_df["Minimum_Stock"]]
    forecast_df = pd.DataFrame({"Date": pd.date_range(start=pd.Timestamp.today(), periods=5, freq="D"), "Predicted_Quantity": [12, 15, 10, 18, 21]})

    st.subheader("Inventory Summary")
    st.dataframe(inventory_df[["Product_ID", "Product_Name", "Quantity", "Inventory_Value", "Stock_Status"]], use_container_width=True)

    st.subheader("Low Stock Report")
    st.dataframe(low_stock[["Product_Name", "Quantity", "Minimum_Stock", "Warehouse"]], use_container_width=True)

    st.subheader("Recommendations")
    for rec in recommendations:
        st.info(f"[{rec['type']}] {rec['message']}")

    st.subheader("Export Report")
    if st.button("Generate PDF"):
        pdf_bytes = create_pdf_report(inventory_df, recommendations, low_stock, forecast_df)
        st.download_button("Download PDF", pdf_bytes, file_name="inventory_report.pdf", mime="application/pdf")

    csv_bytes = inventory_df.to_csv(index=False).encode()
    excel_buffer = io.BytesIO()
    inventory_df.to_excel(excel_buffer, index=False, engine="openpyxl")
    excel_bytes = excel_buffer.getvalue()
    st.download_button("Download CSV", csv_bytes, file_name="inventory_report.csv", mime="text/csv")
    st.download_button("Download Excel", excel_bytes, file_name="inventory_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
