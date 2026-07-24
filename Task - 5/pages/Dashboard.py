from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.helper import build_alerts, format_currency, show_status_message
from utils.visualization import (
    plot_category_distribution,
    plot_category_treemap,
    plot_correlation_heatmap,
    plot_monthly_inventory_trend,
    plot_price_scatter,
    plot_quantity_hist,
    plot_supplier_performance,
    plot_sunburst,
    plot_top_products,
)


def render_dashboard(inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    st.markdown("<h1 style='font-size:2.4rem; margin-bottom:0.3rem;'>📊 Inventory Intelligence Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#d1dce8; margin-top:0; margin-bottom:1rem;'>A modern inventory dashboard with actionable insights and visual clarity.</p>", unsafe_allow_html=True)
    show_status_message("Dashboard loaded successfully", "success")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", len(inventory_df))
    col2.metric("Total Categories", inventory_df["Category"].nunique())
    col3.metric("Total Stock", int(inventory_df["Quantity"].sum()))
    col4.metric("Inventory Value", format_currency(float(inventory_df["Inventory_Value"].sum())))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Low Stock Products", int((inventory_df["Quantity"] <= inventory_df["Minimum_Stock"]).sum()))
    c2.metric("Out of Stock Products", int((inventory_df["Quantity"] == 0).sum()))
    c3.metric("Average Selling Price", format_currency(float(inventory_df["Selling_Price"].mean())))
    c4.metric("Average Purchase Price", format_currency(float(inventory_df["Purchase_Price"].mean())))

    alerts = build_alerts(inventory_df)
    st.subheader("⚠️ Low Stock Alerts")
    if alerts:
        for alert in alerts:
            if alert["Severity"] == "error":
                st.error(f"{alert['Product_Name']} - {alert['Message']} (Qty: {alert['Quantity']})")
            elif alert["Severity"] == "warning":
                st.warning(f"{alert['Product_Name']} - {alert['Message']} (Qty: {alert['Quantity']})")
            else:
                st.info(f"{alert['Product_Name']} - {alert['Message']} (Qty: {alert['Quantity']})")
    else:
        st.success("No stock alerts at the moment")

    st.subheader("Interactive Visualizations")
    tab1, tab2, tab3 = st.tabs(["Trends", "Distribution", "Relationships"])
    with tab1:
        c1, c2 = st.columns(2)
        c1.plotly_chart(plot_category_distribution(inventory_df), width="stretch")
        c2.plotly_chart(plot_monthly_inventory_trend(inventory_df), width="stretch")
        c1, c2 = st.columns(2)
        c1.plotly_chart(plot_supplier_performance(inventory_df), width="stretch")
        c2.plotly_chart(plot_top_products(inventory_df), width="stretch")
    with tab2:
        c1, c2 = st.columns(2)
        c1.plotly_chart(plot_quantity_hist(inventory_df), width="stretch")
        c2.plotly_chart(plot_category_treemap(inventory_df), width="stretch")
        c1, c2 = st.columns(2)
        c1.plotly_chart(plot_sunburst(inventory_df), width="stretch")
        c2.plotly_chart(plot_correlation_heatmap(inventory_df), width="stretch")
    with tab3:
        st.plotly_chart(plot_price_scatter(inventory_df), width="stretch")
