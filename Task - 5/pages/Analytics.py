from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.helper import format_currency, show_status_message


def render_analytics(inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    st.title("📈 Analytics Center")
    show_status_message("Analytics insights generated", "success")

    inventory_df = inventory_df.copy()
    inventory_df["Profit_Value"] = (inventory_df["Selling_Price"] - inventory_df["Purchase_Price"]) * inventory_df["Quantity"]

    fast_moving = inventory_df.sort_values("Monthly_Sales", ascending=False).head(5)
    slow_moving = inventory_df.sort_values("Monthly_Sales", ascending=True).head(5)
    highest_profit = inventory_df.sort_values("Profit_Value", ascending=False).head(5)
    lowest_profit = inventory_df.sort_values("Profit_Value", ascending=True).head(5)
    overstocked = inventory_df[inventory_df["Quantity"] > inventory_df["Maximum_Stock"]]
    dead_stock = inventory_df[inventory_df["Quantity"] == 0]

    st.subheader("Key Insights")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Fast Moving", fast_moving.iloc[0]["Product_Name"] if not fast_moving.empty else "N/A")
    col2.metric("Slow Moving", slow_moving.iloc[0]["Product_Name"] if not slow_moving.empty else "N/A")
    col3.metric("Highest Profit", highest_profit.iloc[0]["Product_Name"] if not highest_profit.empty else "N/A")
    col4.metric("Dead Stock", len(dead_stock))

    st.subheader("Performance Tables")
    tabs = st.tabs(["Fast/Slow", "Profit", "Inventory KPIs"])
    with tabs[0]:
        c1, c2 = st.columns(2)
        c1.dataframe(fast_moving[["Product_Name", "Monthly_Sales", "Quantity"]], use_container_width=True)
        c2.dataframe(slow_moving[["Product_Name", "Monthly_Sales", "Quantity"]], use_container_width=True)
    with tabs[1]:
        c1, c2 = st.columns(2)
        c1.dataframe(highest_profit[["Product_Name", "Profit_Value", "Quantity"]], use_container_width=True)
        c2.dataframe(lowest_profit[["Product_Name", "Profit_Value", "Quantity"]], use_container_width=True)
    with tabs[2]:
        st.dataframe(
            inventory_df.groupby("Category").agg(Inventory_Value=("Inventory_Value", "sum"), Quantity=("Quantity", "sum")).reset_index(),
            use_container_width=True,
        )

    st.subheader("ABC / XYZ Analysis")
    abc = inventory_df.sort_values("Inventory_Value", ascending=False)
    abc["ABC_Class"] = ["A" if i < len(abc) * 0.2 else "B" if i < len(abc) * 0.6 else "C" for i in range(len(abc))]
    xyz = inventory_df.copy()
    xyz["XYZ_Class"] = ["X" if value > xyz["Monthly_Sales"].quantile(0.8) else "Y" if value > xyz["Monthly_Sales"].quantile(0.4) else "Z" for value in xyz["Monthly_Sales"]]
    st.dataframe(abc[["Product_Name", "Inventory_Value", "ABC_Class"]].head(10), use_container_width=True)
    st.dataframe(xyz[["Product_Name", "Monthly_Sales", "XYZ_Class"]].head(10), use_container_width=True)

    st.subheader("Overstock & Dead Stock")
    st.dataframe(overstocked[["Product_Name", "Quantity", "Maximum_Stock"]], use_container_width=True)
    st.dataframe(dead_stock[["Product_Name", "Quantity", "Stock_Status"]], use_container_width=True)
