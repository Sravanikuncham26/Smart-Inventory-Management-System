from __future__ import annotations

import io
from datetime import datetime
from typing import Tuple

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet


def create_pdf_report(df: pd.DataFrame, recommendations: list, low_stock: pd.DataFrame, forecast_df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph("Smart Inventory Management System", styles["Title"]))
    story.append(Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Inventory Summary", styles["Heading2"]))
    summary_data = [["Metric", "Value"], ["Total Products", len(df)], ["Total Stock", int(df["Quantity"].sum())], ["Inventory Value", f"${df['Inventory_Value'].sum():,.2f}"]]
    table = Table(summary_data)
    table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4e79')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke), ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)]))
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(Paragraph("Low Stock Report", styles["Heading2"]))
    low_table = Table([["Product", "Quantity", "Minimum Stock"]]+[[row["Product_Name"], row["Quantity"], row["Minimum_Stock"]] for _, row in low_stock.iterrows()])
    low_table.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, colors.grey)]))
    story.append(low_table)
    story.append(Spacer(1, 12))
    story.append(Paragraph("Recommendations", styles["Heading2"]))
    for rec in recommendations:
        story.append(Paragraph(f"- {rec['message']}", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Forecast Results", styles["Heading2"]))
    forecast_table = Table([["Date", "Predicted Quantity"]]+[[row["Date"].strftime('%Y-%m-%d'), row["Predicted_Quantity"]] for _, row in forecast_df.head(5).iterrows()])
    forecast_table.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, colors.grey)]))
    story.append(forecast_table)
    doc.build(story)
    return buffer.getvalue()
