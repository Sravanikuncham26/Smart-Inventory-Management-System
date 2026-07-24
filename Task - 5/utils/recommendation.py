from __future__ import annotations

from typing import List, Dict

import pandas as pd


def generate_recommendations(df: pd.DataFrame) -> List[Dict[str, object]]:
    recommendations: List[Dict[str, object]] = []
    low_stock = df[df["Quantity"] <= df["Minimum_Stock"]].copy()
    for _, row in low_stock.head(8).iterrows():
        recommendations.append(
            {
                "type": "Restock",
                "message": f"Restock {row['Product_Name']} immediately. Current quantity: {row['Quantity']}",
                "priority": "High",
            }
        )

    overstocked = df[df["Quantity"] > df["Maximum_Stock"]]
    if not overstocked.empty:
        recommendations.append(
            {
                "type": "Reduce Stock",
                "message": f"Reduce stock for {overstocked.iloc[0]['Product_Name']} to avoid excess inventory.",
                "priority": "Medium",
            }
        )

    category_summary = df.groupby("Category").agg(Inventory_Value=("Inventory_Value", "sum"), Quantity=("Quantity", "sum")).reset_index()
    top_category = category_summary.sort_values("Inventory_Value", ascending=False).iloc[0]
    recommendations.append(
        {
            "type": "Category Investment",
            "message": f"Increase purchase of {top_category['Category']} due to strong inventory value contribution.",
            "priority": "Medium",
        }
    )

    supplier_summary = df.groupby("Supplier").agg(Inventory_Value=("Inventory_Value", "sum"), Quantity=("Quantity", "sum")).reset_index()
    best_supplier = supplier_summary.sort_values("Inventory_Value", ascending=False).iloc[0]
    recommendations.append(
        {
            "type": "Supplier Insight",
            "message": f"Supplier {best_supplier['Supplier']} performs best based on cumulative inventory value.",
            "priority": "Low",
        }
    )
    return recommendations
