from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.helper import format_currency, show_status_message


def render_inventory(inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    st.title("📦 Inventory Management")
    st.caption("Search, filter, and manage stock with a polished interface")
    show_status_message("Inventory controls ready", "success")

    with st.expander("Search and Filter"):
        search_term = st.text_input("Search by Product Name or ID")
        category = st.selectbox("Category", ["All"] + sorted(inventory_df["Category"].unique().tolist()))
        warehouse = st.selectbox("Warehouse", ["All"] + sorted(inventory_df["Warehouse"].unique().tolist()))
        supplier = st.selectbox("Supplier", ["All"] + sorted(inventory_df["Supplier"].unique().tolist()))
        stock_status = st.selectbox("Stock Status", ["All"] + sorted(inventory_df["Stock_Status"].unique().tolist()))
        sort_by = st.selectbox("Sort By", ["Quantity", "Inventory_Value", "Selling_Price", "Purchase_Price"])

        filtered = inventory_df.copy()
        if search_term:
            filtered = filtered[filtered["Product_Name"].str.contains(search_term, case=False, na=False) | filtered["Product_ID"].astype(str).str.contains(search_term, case=False, na=False)]
        if category != "All":
            filtered = filtered[filtered["Category"] == category]
        if warehouse != "All":
            filtered = filtered[filtered["Warehouse"] == warehouse]
        if supplier != "All":
            filtered = filtered[filtered["Supplier"] == supplier]
        if stock_status != "All":
            filtered = filtered[filtered["Stock_Status"] == stock_status]
        filtered = filtered.sort_values(sort_by, ascending=False)

    st.dataframe(filtered[["Product_ID", "Product_Name", "Category", "Supplier", "Warehouse", "Quantity", "Minimum_Stock", "Selling_Price", "Inventory_Value", "Stock_Status"]], use_container_width=True)

    with st.expander("➕ Add Product"):
        with st.form("add_product"):
            product_id = st.text_input("Product ID")
            product_name = st.text_input("Product Name")
            category = st.text_input("Category")
            supplier = st.text_input("Supplier")
            purchase_price = st.number_input("Purchase Price", min_value=0.0)
            selling_price = st.number_input("Selling Price", min_value=0.0)
            quantity = st.number_input("Quantity", min_value=0)
            minimum_stock = st.number_input("Minimum Stock", min_value=0)
            maximum_stock = st.number_input("Maximum Stock", min_value=0)
            warehouse = st.text_input("Warehouse")
            submitted = st.form_submit_button("Add")
            if submitted:
                new_row = pd.DataFrame([{"Product_ID": product_id, "Product_Name": product_name, "Category": category, "Supplier": supplier, "Purchase_Price": purchase_price, "Selling_Price": selling_price, "Quantity": int(quantity), "Minimum_Stock": int(minimum_stock), "Maximum_Stock": int(maximum_stock), "Warehouse": warehouse, "Stock_Status": "In Stock", "Stock_Entry_Date": pd.Timestamp.today(), "Monthly_Sales": 0, "Lead_Time": 7, "Inventory_Value": purchase_price * quantity}])
                inventory_df = pd.concat([inventory_df, new_row], ignore_index=True)
                st.success("Product added successfully")

    with st.expander("🧾 Product Details"):
        product = st.selectbox("Select product", inventory_df["Product_Name"].tolist())
        selected = inventory_df[inventory_df["Product_Name"] == product].iloc[0]
        st.write(selected.to_dict())
