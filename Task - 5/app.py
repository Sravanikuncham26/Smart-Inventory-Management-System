from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Tuple

import pandas as pd
import streamlit as st

from utils.helper import apply_theme, format_currency, init_session_state
from utils.preprocessing import load_inventory_data

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "dataset"
INVENTORY_PATH = DATA_DIR / "inventory.csv"
SALES_PATH = DATA_DIR / "sales_history.csv"


@st.cache_data(show_spinner=False)
def load_app_data() -> Tuple[pd.DataFrame, pd.DataFrame]:
    return load_inventory_data(INVENTORY_PATH, SALES_PATH)


def authenticate() -> None:
    if "authenticated" not in st.session_state:
        init_session_state()

    if st.session_state.authenticated:
        return

    st.set_page_config(page_title="Smart Inventory Management", page_icon="📦", layout="wide")
    st.markdown("<h1 style='text-align:center;'>Smart Inventory Management System</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;'>Secure inventory intelligence for modern operations</p>", unsafe_allow_html=True)

    with st.form("login_form"):
        username = st.text_input("Username", value="admin")
        password = st.text_input("Password", type="password", value="admin123")
        submitted = st.form_submit_button("Login")
        if submitted:
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            if username == "admin" and hashed_password == hashlib.sha256("admin123".encode()).hexdigest():
                st.session_state.authenticated = True
                st.session_state.current_user = username
                st.session_state.theme = st.session_state.get("theme", "dark")
                st.rerun()
            else:
                st.error("Invalid credentials")


def render_page(page_name: str, inventory_df: pd.DataFrame, sales_df: pd.DataFrame) -> None:
    if page_name == "Dashboard":
        from pages.Dashboard import render_dashboard
        render_dashboard(inventory_df, sales_df)
    elif page_name == "Inventory":
        from pages.Inventory import render_inventory
        render_inventory(inventory_df, sales_df)
    elif page_name == "Analytics":
        from pages.Analytics import render_analytics
        render_analytics(inventory_df, sales_df)
    elif page_name == "Forecast":
        from pages.Forecast import render_forecast
        render_forecast(inventory_df, sales_df)
    elif page_name == "Reports":
        from pages.Reports import render_reports
        render_reports(inventory_df, sales_df)
    elif page_name == "Settings":
        from pages.Settings import render_settings
        render_settings(inventory_df, sales_df)
    else:
        st.info("Choose a page from the sidebar")


def main() -> None:
    authenticate()
    if not st.session_state.authenticated:
        return

    st.set_page_config(page_title="Smart Inventory Management", page_icon="📦", layout="wide")
    apply_theme(st.session_state.get("theme", "dark"))

    logo_path = ROOT / "assets" / "logo.png"
    if logo_path.exists() and logo_path.stat().st_size > 0:
        st.sidebar.image(str(logo_path), width="stretch")
    else:
        st.sidebar.title("Smart Inventory")
    st.sidebar.caption(f"Welcome, {st.session_state.current_user}")

    page_options = ["Dashboard", "Inventory", "Analytics", "Forecast", "Reports", "Settings"]
    page_name = st.sidebar.radio("Navigation", page_options, index=0)

    inventory_df, sales_df = load_app_data()

    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.current_user = None
        st.rerun()

    render_page(page_name, inventory_df, sales_df)


if __name__ == "__main__":
    main()
