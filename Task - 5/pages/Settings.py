from __future__ import annotations

import hashlib

import pandas as pd
import streamlit as st

from utils.helper import generate_barcode, generate_qr_code, save_uploaded_image, show_status_message


def render_settings(inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    st.title("⚙️ Settings & Extras")
    show_status_message("Settings panel ready", "success")

    theme = st.selectbox("Theme", ["dark", "light"], index=0)
    if st.button("Apply Theme"):
        st.session_state.theme = theme
        st.success(f"Theme set to {theme}")

    st.subheader("User Security")
    st.write("Admin credentials are preconfigured for demo purposes.")
    if st.button("Hash Password"):
        password = "admin123"
        st.code(hashlib.sha256(password.encode()).hexdigest())

    st.subheader("Barcode & QR")
    product_name = st.text_input("Enter product name")
    if st.button("Generate QR"):
        if product_name:
            qr_bytes = generate_qr_code(product_name)
            st.image(qr_bytes)
        else:
            st.warning("Product name required")
    if st.button("Generate Barcode"):
        if product_name:
            barcode_bytes = generate_barcode(product_name)
            st.image(barcode_bytes)
        else:
            st.warning("Product name required")

    st.subheader("Upload Logo")
    uploaded = st.file_uploader("Upload logo image", type=["png", "jpg", "jpeg"])
    if uploaded is not None:
        path = save_uploaded_image(uploaded)
        st.success(f"Saved to {path}")
