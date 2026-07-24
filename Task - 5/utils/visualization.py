from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_category_distribution(df: pd.DataFrame):
    fig = px.pie(df, names="Category", values="Quantity", title="Category Distribution")
    return fig


def plot_top_products(df: pd.DataFrame):
    top_df = df.sort_values("Quantity", ascending=False).head(10)
    fig = px.bar(top_df, x="Product_Name", y="Quantity", color="Quantity", title="Top 10 Products by Quantity")
    fig.update_layout(xaxis_tickangle=-35)
    return fig


def plot_supplier_performance(df: pd.DataFrame):
    grouped = df.groupby("Supplier").agg(Inventory_Value=("Inventory_Value", "sum"), Quantity=("Quantity", "sum")).reset_index()
    fig = px.bar(grouped, x="Supplier", y="Inventory_Value", color="Quantity", title="Supplier Performance")
    return fig


def plot_monthly_inventory_trend(df: pd.DataFrame):
    monthly = df.groupby(df["Stock_Entry_Date"].dt.to_period("M")).agg(Inventory_Value=("Inventory_Value", "sum"), Quantity=("Quantity", "sum")).reset_index()
    monthly["Stock_Entry_Date"] = monthly["Stock_Entry_Date"].astype(str)
    fig = px.line(monthly, x="Stock_Entry_Date", y="Inventory_Value", title="Monthly Inventory Trend")
    return fig


def plot_price_scatter(df: pd.DataFrame):
    fig = px.scatter(df, x="Purchase_Price", y="Selling_Price", color="Category", hover_name="Product_Name", title="Purchase Price vs Selling Price")
    return fig


def plot_quantity_hist(df: pd.DataFrame):
    fig = px.histogram(df, x="Quantity", nbins=30, title="Quantity Distribution")
    return fig


def plot_correlation_heatmap(df: pd.DataFrame):
    numeric_cols = df.select_dtypes(include=["number"]).columns
    corr = df[numeric_cols].corr().round(2)
    fig = px.imshow(corr, text_auto=True, title="Correlation Matrix")
    return fig


def plot_category_treemap(df: pd.DataFrame):
    fig = px.treemap(df, path=["Category", "Product_Name"], values="Inventory_Value", title="Category Inventory Value")
    return fig


def plot_sunburst(df: pd.DataFrame):
    fig = px.sunburst(df, path=["Warehouse", "Category", "Product_Name"], values="Inventory_Value", title="Warehouse → Category → Products")
    return fig


def plot_forecast_chart(forecast_df: pd.DataFrame):
    fig = px.line(forecast_df, x="Date", y="Predicted_Quantity", markers=True, title="Forecasted Demand")
    return fig
