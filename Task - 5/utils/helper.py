from __future__ import annotations

import base64
import io
import os
from datetime import datetime
from typing import Dict, List

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


def init_session_state() -> None:
    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("current_user", None)
    st.session_state.setdefault("theme", "dark")


def apply_theme(theme: str) -> None:
    if theme == "dark":
        st.markdown(
            """
            <style>
            body, .stApp, .stApp div.block-container, .main, .reportview-container {
                background: linear-gradient(180deg, #07111f 0%, #0e1b34 100%) !important;
                color: #eef4ff !important;
            }
            .stMetric, .stAlert, .css-1d391kg, .css-1lcbmhc, .css-1v3fvcr, .css-12oz5g7 {
                background: rgba(255,255,255,0.18) !important;
                border: 1px solid rgba(255,255,255,0.24) !important;
                box-shadow: 0 24px 52px rgba(0,0,0,0.30) !important;
                border-radius: 22px !important;
                padding: 1.2rem !important;
            }
            .stMetric .metric-label, .stMetric .value, .stTextInput>div, .stSelectbox>div, .stNumberInput>div {
                color: #eef4ff !important;
            }
            .stMetric .value {
                font-size: 2.4rem !important;
                text-shadow: 0 4px 16px rgba(0,0,0,0.4) !important;
            }
            .stButton>button, .stDownloadButton>button {
                background: #2c88ff !important;
                color: #ffffff !important;
                border-radius: 14px !important;
                border: none !important;
            }
            .stAlert>div {
                background: rgba(255,255,255,0.12) !important;
            }
            .css-10trblm, .css-1lcbmhc, .css-1v3fvcr {
                background: rgba(255,255,255,0.10) !important;
                border: 1px solid rgba(255,255,255,0.18) !important;
            }
            h1, h2, h3, h4, h5, h6, p, label, span, div {
                color: #eef4ff !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            body, .stApp, .block-container, .main, .reportview-container {
                background: #f7f9fc !important;
                color: #000000 !important;
            }
            .stSidebar, .css-1lcbmhc, .css-1v3fvcr, .css-10trblm {
                color: #000000 !important;
            }
            .stMetric, .css-1d391kg .css-1wrcr25, .css-12oz5g7 {
                background: #ffffff !important;
                border: 1px solid #e5eaf2 !important;
                box-shadow: 0 10px 30px rgba(0,0,0,0.06) !important;
                border-radius: 16px !important;
                padding: 1rem !important;
                color: #000000 !important;
            }
            .css-10trblm, .css-1lcbmhc, .css-1v3fvcr {
                background: #ffffff !important;
                border-radius: 16px !important;
                border: 1px solid #ebeff5 !important;
                color: #000000 !important;
            }
            .title, h1, h2, h3, h4, h5, h6, p, label, span {
                color: #000000 !important;
            }
            .stAlert {
                border-radius: 14px !important;
                color: #000000 !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


def format_currency(value: float) -> str:
    return f"${value:,.2f}"


def build_alerts(df: pd.DataFrame) -> List[Dict[str, object]]:
    alerts: List[Dict[str, object]] = []
    for _, row in df.iterrows():
        quantity = int(row["Quantity"])
        min_stock = int(row["Minimum_Stock"])
        if quantity == 0:
            severity = "error"
            message = "Out of stock"
        elif quantity <= min_stock:
            severity = "warning"
            message = "Below minimum stock"
        elif quantity < 5:
            severity = "critical"
            message = "Critical low inventory"
        else:
            continue
        alerts.append(
            {
                "Product_Name": row["Product_Name"],
                "Quantity": quantity,
                "Minimum_Stock": min_stock,
                "Severity": severity,
                "Message": message,
            }
        )
    return alerts


def generate_qr_code(data: str) -> bytes:
    import qrcode

    img = qrcode.make(data)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def generate_barcode(data: str) -> bytes:
    from barcode import Code128
    from barcode.writer import ImageWriter

    buffer = io.BytesIO()
    Code128(data, writer=ImageWriter()).write(buffer)
    return buffer.getvalue()


def save_uploaded_image(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    save_path = os.path.join("assets", uploaded_file.name)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return save_path


def create_download_link(data: bytes, filename: str, mime_type: str) -> str:
    b64 = base64.b64encode(data).decode()
    href = f"data:{mime_type};base64,{b64}"
    return f'<a href="{href}" download="{filename}">Download {filename}</a>'


def show_status_message(message: str, kind: str = "info") -> None:
    if kind == "success":
        st.success(message)
    elif kind == "warning":
        st.warning(message)
    elif kind == "error":
        st.error(message)
    else:
        st.info(message)
