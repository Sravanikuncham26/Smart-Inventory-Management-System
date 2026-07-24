from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd


def load_inventory_data(inventory_path: Path, sales_path: Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load and clean inventory and sales history data."""
    inventory_df = pd.read_csv(inventory_path)
    sales_df = pd.read_csv(sales_path)
    inventory_df = clean_inventory_data(inventory_df)
    sales_df = clean_sales_data(sales_df)
    return inventory_df, sales_df


def clean_inventory_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the inventory dataframe and derive useful columns."""
    df = df.copy()
    df = df.drop_duplicates()
    df = df.reset_index(drop=True)

    for col in ["Product_ID", "Product_Name", "Category", "Supplier", "Warehouse", "Stock_Status"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    if "Stock_Entry_Date" in df.columns:
        df["Stock_Entry_Date"] = pd.to_datetime(df["Stock_Entry_Date"], errors="coerce")
        df["Stock_Entry_Date"] = df["Stock_Entry_Date"].fillna(pd.Timestamp.today().normalize())

    numeric_columns = ["Purchase_Price", "Selling_Price", "Quantity", "Minimum_Stock", "Maximum_Stock", "Monthly_Sales", "Lead_Time", "Inventory_Value"]
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df["Purchase_Price"] = df["Purchase_Price"].fillna(df["Purchase_Price"].median())
    df["Selling_Price"] = df["Selling_Price"].fillna(df["Selling_Price"].median())
    df["Quantity"] = df["Quantity"].fillna(0).astype(int)
    df["Minimum_Stock"] = df["Minimum_Stock"].fillna(10).astype(int)
    df["Maximum_Stock"] = df["Maximum_Stock"].fillna(np.clip(df["Minimum_Stock"] * 3, 20, 250)).astype(int)
    df["Monthly_Sales"] = df["Monthly_Sales"].fillna(df["Monthly_Sales"].mean()).astype(float)
    df["Lead_Time"] = df["Lead_Time"].fillna(7).astype(int)

    if "Inventory_Value" not in df.columns or df["Inventory_Value"].isna().all():
        df["Inventory_Value"] = df["Quantity"] * df["Purchase_Price"]
    else:
        df["Inventory_Value"] = pd.to_numeric(df["Inventory_Value"], errors="coerce")
        df["Inventory_Value"] = df["Inventory_Value"].fillna(df["Quantity"] * df["Purchase_Price"])

    df["Stock_Status"] = np.select(
        [df["Quantity"] == 0, df["Quantity"] <= df["Minimum_Stock"], df["Quantity"] < 5],
        ["Out of Stock", "Low Stock", "Critical"],
        default="In Stock",
    )

    df["Category"] = df["Category"].fillna("Uncategorized")
    df["Supplier"] = df["Supplier"].fillna("Unknown Supplier")
    df["Warehouse"] = df["Warehouse"].fillna("Central")

    df["Profit_Margin"] = df["Selling_Price"] - df["Purchase_Price"]
    df["Profit_Value"] = df["Profit_Margin"] * df["Quantity"]

    return df


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the sales history dataframe."""
    df = df.copy()
    df = df.drop_duplicates()
    df = df.reset_index(drop=True)
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    elif "Month" in df.columns:
        df["Date"] = pd.to_datetime(df["Month"], errors="coerce")
    else:
        df["Date"] = pd.Timestamp.today().normalize()

    df["Product_ID"] = df["Product_ID"].astype(str).str.strip()
    df["Units_Sold"] = pd.to_numeric(df["Units_Sold"], errors="coerce").fillna(0)
    df["Units_Sold"] = df["Units_Sold"].astype(float)
    df = df.dropna(subset=["Product_ID"])
    return df
