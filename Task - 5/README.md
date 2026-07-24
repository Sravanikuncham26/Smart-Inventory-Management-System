# Smart Inventory Management System

## Overview
Smart Inventory Management System is a full-stack-style Streamlit application for modern inventory operations. It combines a professional UI, interactive analytics, inventory management tools, alerting, forecasting, and report generation in one place.

## Features
- Secure login and session management
- Interactive dashboard with metrics and charts
- Inventory search, filter, and CRUD-style interface
- Low-stock and out-of-stock alerting
- Demand forecasting with model comparison
- Business recommendations and report export
- Theme toggle, QR/barcode generation, and settings panel

## Installation
1. Create a virtual environment
2. Install dependencies
3. Run the app

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Folder Structure
- app.py: entry point
- pages/: dashboard, inventory, analytics, forecast, reports, settings
- dataset/: demo inventory and sales data
- models/: saved forecasting model
- utils/: data cleaning, visualization, forecasting, recommendations, reporting
- exports/: generated reports

## Screenshots
- Dashboard preview: coming soon
- Analytics preview: coming soon
- Forecasting preview: coming soon

## Future Enhancements
- Authentication with database-backed users
- Real-time inventory integrations
- Mobile-first UI improvements
- Advanced anomaly detection
