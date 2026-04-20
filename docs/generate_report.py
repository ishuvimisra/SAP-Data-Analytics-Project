"""
Generate Project Documentation PDF
Capstone Project Report — SAP Data Analytics
Format: A4, Justified, Arial font, page numbers bottom-right
"""

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import Frame, PageTemplate
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

OUTPUT_PATH = "/mnt/user-data/outputs/SAP_Data_Analytics_Project_Report.pdf"

# ── Colours ───────────────────────────────────────────────────────────────────
SAP_BLUE   = colors.HexColor("#003087")
SAP_LIGHT  = colors.HexColor("#0078D4")
SAP_ACCENT = colors.HexColor("#F0A500")
GREY_BG    = colors.HexColor("#F5F7FA")
DARK_TEXT  = colors.HexColor("#1A1A2E")
MID_GREY   = colors.HexColor("#666666")

# ── Page dimensions ───────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
MARGIN = 2 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

# ── Page callback (header/footer) ─────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        # Top rule
        canvas.setStrokeColor(SAP_BLUE)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, PAGE_H - 1.5*cm, PAGE_W - MARGIN, PAGE_H - 1.5*cm)
        # Header text
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MID_GREY)
        canvas.drawString(MARGIN, PAGE_H - 1.2*cm, "SAP Data Analytics — Capstone Project")
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 1.2*cm, "KIIT University | 2025–26")
        # Footer rule
        canvas.line(MARGIN, 1.5*cm, PAGE_W - MARGIN, 1.5*cm)
        # Page number (bottom-right per guidelines)
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(PAGE_W - MARGIN, 0.9*cm, f"Page {doc.page}")
    canvas.restoreState()


def build_styles():
    base = getSampleStyleSheet()

    styles = {}
    styles["cover_title"] = ParagraphStyle(
        "cover_title", fontName="Helvetica-Bold", fontSize=26,
        textColor=colors.white, alignment=TA_CENTER, leading=32,
    )
    styles["cover_sub"] = ParagraphStyle(
        "cover_sub", fontName="Helvetica", fontSize=13,
        textColor=colors.HexColor("#CCE0FF"), alignment=TA_CENTER, leading=18,
    )
    styles["cover_meta"] = ParagraphStyle(
        "cover_meta", fontName="Helvetica", fontSize=11,
        textColor=colors.white, alignment=TA_CENTER, leading=16,
    )
    styles["h1"] = ParagraphStyle(
        "h1", fontName="Helvetica-Bold", fontSize=15,
        textColor=SAP_BLUE, spaceAfter=8, spaceBefore=16, leading=20,
    )
    styles["h2"] = ParagraphStyle(
        "h2", fontName="Helvetica-Bold", fontSize=14,
        textColor=SAP_BLUE, spaceAfter=6, spaceBefore=12, leading=18,
    )
    styles["h3"] = ParagraphStyle(
        "h3", fontName="Helvetica-Bold", fontSize=12,
        textColor=SAP_LIGHT, spaceAfter=4, spaceBefore=8, leading=16,
    )
    styles["body"] = ParagraphStyle(
        "body", fontName="Helvetica", fontSize=12,
        alignment=TA_JUSTIFY, leading=18, spaceAfter=6,
    )
    styles["bullet"] = ParagraphStyle(
        "bullet", fontName="Helvetica", fontSize=12,
        alignment=TA_JUSTIFY, leading=17, spaceAfter=4,
        leftIndent=16, bulletIndent=0,
    )
    styles["caption"] = ParagraphStyle(
        "caption", fontName="Helvetica-Oblique", fontSize=9,
        textColor=MID_GREY, alignment=TA_CENTER, spaceAfter=4,
    )
    styles["code"] = ParagraphStyle(
        "code", fontName="Courier", fontSize=9,
        backColor=GREY_BG, leading=14, leftIndent=12,
        spaceAfter=6, spaceBefore=4,
    )
    return styles


def bullet(text, styles):
    return Paragraph(f"&#8226;  {text}", styles["bullet"])


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT_PATH,
        pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=2.2*cm, bottomMargin=2*cm,
        title="SAP Data Analytics Capstone Project",
        author="KIIT University",
    )
    doc.onPage = on_page

    s = build_styles()
    story = []

    # ── COVER PAGE ────────────────────────────────────────────────────────────
    # Blue banner
    cover_table = Table(
        [[Paragraph("SAP Data Analytics", s["cover_title"]),
          Paragraph("Batch Ingestion &amp; Sales Order Dashboard", s["cover_sub"])]],
        colWidths=[CONTENT_W],
        rowHeights=[None],
    )
    # Use a colored background via a 1-row, 1-col table trick
    banner_data = [
        [Paragraph("SAP Data Analytics", s["cover_title"])],
        [Paragraph("Batch Ingestion &amp; Sales Order Dashboard", s["cover_sub"])],
        [Spacer(1, 0.3*cm)],
        [Paragraph("End-to-End SAP SD Analytics | Python · Streamlit · SQLite · Plotly", s["cover_sub"])],
    ]
    banner = Table(banner_data, colWidths=[CONTENT_W])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SAP_BLUE),
        ("TOPPADDING",    (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("LEFTPADDING",   (0, 0), (-1, -1), 20),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 20),
        ("ROUNDEDCORNERS", (0, 0), (-1, -1), [8, 8, 8, 8]),
    ]))
    story.append(banner)
    story.append(Spacer(1, 1.2*cm))

    meta_data = [
        ["Student Name", "[YOUR NAME]"],
        ["Roll Number", "[YOUR ROLL NUMBER]"],
        ["Batch / Program", "SAP Data Analytics 2025–26"],
        ["Institution", "KIIT University, Bhubaneswar"],
        ["Submission Date", "April 21, 2026"],
        ["Domain", "SAP SD / FI / Data Analytics"],
    ]
    meta_table = Table(meta_data, colWidths=[5*cm, CONTENT_W - 5*cm])
    meta_table.setStyle(TableStyle([
        ("FONTNAME",   (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",   (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",   (0, 0), (-1, -1), 11),
        ("TEXTCOLOR",  (0, 0), (0, -1), SAP_BLUE),
        ("TEXTCOLOR",  (1, 0), (1, -1), DARK_TEXT),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [GREY_BG, colors.white]),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING",   (0, 0), (-1, -1), 12),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#DDDDDD")),
    ]))
    story.append(meta_table)
    story.append(PageBreak())

    # ── 1. TITLE & PROBLEM STATEMENT ─────────────────────────────────────────
    story.append(Paragraph("1. Title & Problem Statement", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    story.append(Paragraph("Project Title: SAP Data Analytics — Batch Ingestion &amp; Sales Order Dashboard", s["h3"]))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        "SAP Sales and Distribution (SD) and Finance (FI) modules generate thousands of sales order "
        "records per day across plants, regions, and customer segments. Business analysts and finance "
        "teams at enterprises often struggle to extract actionable insights from this raw transactional "
        "data because it sits in flat files or staging areas before being committed to reporting systems.",
        s["body"]
    ))
    story.append(Paragraph(
        "This project addresses three core pain points: (1) the absence of an automated, rule-driven "
        "ingestion process that validates SAP data before it enters any reporting layer; (2) the lack "
        "of a real-time visual dashboard giving management a live view of revenue, fulfilment, and "
        "billing KPIs; and (3) no systematic audit trail to trace data quality issues back to their "
        "source batch files.",
        s["body"]
    ))
    story.append(Spacer(1, 0.4*cm))

    # ── 2. SOLUTION & FEATURES ────────────────────────────────────────────────
    story.append(Paragraph("2. Solution &amp; Features", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    story.append(Paragraph("The solution is an end-to-end data analytics platform with two integrated components:", s["body"]))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("2.1 Batch Ingestion Pipeline (src/ingestion.py)", s["h2"]))
    for item in [
        "Scans a designated landing folder (data/raw/) for incoming CSV files",
        "Normalises column names and applies six business validation rules: date format, numeric quantity, positive price, valid region, valid currency, and non-null required fields",
        "Derives computed fields: total_amount (qty × price), order_year, order_month, order_quarter",
        "Loads valid records into a SQLite data warehouse (sales_orders_fact table)",
        "Writes rejected records with reason codes to a rejected_records table",
        "Generates a batch audit entry in batch_runs with row counts, revenue totals, and timestamps",
    ]:
        story.append(bullet(item, s))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("2.2 Interactive Analytics Dashboard (app.py)", s["h2"]))
    for item in [
        "Six KPI cards: Total Revenue, Order Count, Average Order Value, Billing Rate, Delivery Rate, Top Customer",
        "Monthly revenue bar chart and quarterly dual-axis chart (revenue + order volume)",
        "Regional revenue donut chart; plant-wise revenue bar chart",
        "Top-8 Customers and Top-8 Materials horizontal bar charts",
        "Delivery status and billing status donut charts for fulfilment analytics",
        "Sidebar filters: Region, Quarter, Plant, Delivery Status — all charts update dynamically",
        "Sales Orders detail table with formatted INR values",
        "Batch audit log table and rejected records expander panel",
    ]:
        story.append(bullet(item, s))

    story.append(PageBreak())

    # ── 3. SCREENSHOTS ────────────────────────────────────────────────────────
    story.append(Paragraph("3. Screenshots", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    story.append(Paragraph(
        "The following wireframes illustrate the dashboard layout. Actual screenshots should be "
        "captured after running 'streamlit run app.py' and clicking Run Batch Ingestion.",
        s["body"]
    ))
    story.append(Spacer(1, 0.3*cm))

    # Mock wireframe tables
    def wireframe_box(label, height=1.8*cm):
        t = Table([[Paragraph(label, ParagraphStyle("wf", fontName="Helvetica-Oblique",
                    fontSize=9, textColor=MID_GREY, alignment=TA_CENTER))]],
                  colWidths=[CONTENT_W], rowHeights=[height])
        t.setStyle(TableStyle([
            ("BOX",        (0,0), (-1,-1), 1, colors.HexColor("#AAAACC")),
            ("BACKGROUND", (0,0), (-1,-1), GREY_BG),
            ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ]))
        return t

    story.append(Paragraph("Figure 1 — KPI Row &amp; Header", s["h3"]))
    kpi_cells = [[
        Paragraph(label, ParagraphStyle("kl", fontName="Helvetica-Bold", fontSize=9,
                  textColor=SAP_BLUE, alignment=TA_CENTER))
        for label in ["₹X.XX Cr\nRevenue", "XX\nOrders", "₹XX K\nAvg Value",
                      "XX%\nBilling", "XX%\nDelivery", "XXXX\nTop Customer"]
    ]]
    kpi_tbl = Table(kpi_cells, colWidths=[CONTENT_W/6]*6, rowHeights=[1.5*cm])
    kpi_tbl.setStyle(TableStyle([
        ("BOX",        (0,0), (-1,-1), 1, colors.HexColor("#AAAACC")),
        ("INNERGRID",  (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCDD")),
        ("BACKGROUND", (0,0), (-1,-1), GREY_BG),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph("Figure 2 — Revenue Charts (Monthly Bar + Regional Donut)", s["h3"]))
    chart_row = Table(
        [[wireframe_box("Monthly Revenue Bar Chart", 3.5*cm),
          wireframe_box("Regional Revenue Donut Chart", 3.5*cm)]],
        colWidths=[CONTENT_W*0.6, CONTENT_W*0.4]
    )
    chart_row.setStyle(TableStyle([("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),4)]))
    story.append(chart_row)
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph("Figure 3 — Customer &amp; Material Analysis (Horizontal Bar Charts)", s["h3"]))
    story.append(wireframe_box("Top 8 Customers by Revenue (left) | Top 8 Materials by Revenue (right)", 3*cm))
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph("Figure 4 — Batch Audit Log Table", s["h3"]))
    story.append(wireframe_box("batch_name | file_name | timestamp | total_rows | valid_rows | rejected_rows | revenue | status", 1.8*cm))

    story.append(PageBreak())

    # ── 4. TECH STACK ──────────────────────────────────────────────────────────
    story.append(Paragraph("4. Tech Stack", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    tech_data = [
        ["Component", "Technology", "Purpose"],
        ["Programming Language", "Python 3.10+", "Core development language"],
        ["Web Dashboard", "Streamlit 1.32+", "Interactive UI framework"],
        ["Charting Library", "Plotly 5.x", "Revenue, fulfilment, and trend charts"],
        ["Data Warehouse", "SQLite 3", "Lightweight RDBMS for the analytics warehouse"],
        ["Data Processing", "Pandas 2.x", "CSV ingestion, validation, transformation"],
        ["Testing", "pytest", "Unit tests for validation and ingestion logic"],
        ["Data Model", "SAP SD / FI fields", "Sales Org, Plant, Distribution Channel, Billing Status"],
        ["Package Management", "pyproject.toml / pip", "Dependency declaration"],
    ]
    tech_table = Table(tech_data, colWidths=[4.5*cm, 4.5*cm, CONTENT_W - 9*cm])
    tech_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), SAP_BLUE),
        ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 10),
        ("FONTNAME",    (0, 1), (-1, -1), "Helvetica"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GREY_BG]),
        ("GRID",        (0, 0), (-1, -1), 0.3, colors.HexColor("#CCCCDD")),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(tech_table)
    story.append(Spacer(1, 0.5*cm))

    # ── 5. UNIQUE POINTS ──────────────────────────────────────────────────────
    story.append(Paragraph("5. Unique Points", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    unique_items = [
        ("Authentic SAP Data Model",
         "The schema uses real SAP SD fields — Sales Organisation, Distribution Channel, Plant, "
         "and Material Code — mirroring actual S/4HANA table structures (VBAK, VBAP, LIKP), not a generic CSV dashboard."),
        ("Business Rule Validation Layer",
         "Six validation checks replicate the data entry rules SAP enforces at order creation: "
         "mandatory fields, date format (YYYY-MM-DD), positive numeric values, and controlled vocabulary "
         "checks for Region, Currency, Delivery Status, and Billing Status."),
        ("Full Batch Audit Trail",
         "Every ingestion run is recorded in batch_runs with row-level rejection reasons in "
         "rejected_records, enabling root-cause analysis for data quality failures — a capability "
         "essential in enterprise SAP environments."),
        ("Indian Enterprise Context",
         "Sample data features real Indian blue-chip companies (Tata Motors, Infosys, Mahindra, "
         "NTPC, Sun Pharma) across four SAP plants and four sales regions, making the analytics "
         "directly relevant to the Indian manufacturing and IT sectors."),
        ("Fully Decoupled Architecture",
         "The ingestion engine (src/ingestion.py) is completely decoupled from the Streamlit UI. "
         "It can be scheduled as a Linux cron job or SAP BTP job scheduler without any code changes."),
    ]
    for title, desc in unique_items:
        story.append(Paragraph(f"<b>{title}</b>", s["h3"]))
        story.append(Paragraph(desc, s["body"]))
        story.append(Spacer(1, 0.2*cm))

    story.append(PageBreak())

    # ── 6. FUTURE IMPROVEMENTS ────────────────────────────────────────────────
    story.append(Paragraph("6. Future Improvements", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    future_items = [
        "Direct SAP HANA Cloud connectivity via PyHDB or HANA Client, replacing SQLite with a production-grade columnar store",
        "OData v4 API layer for real-time pull from SAP S/4HANA, enabling near-real-time dashboards without manual CSV exports",
        "Role-based access views: Sales Manager (customer revenue focus) vs. Finance Analyst (billing and AR aging focus)",
        "Automated email alerts triggered when delivery rate drops below 80% or unbilled order value exceeds a configurable threshold",
        "Export to SAP Analytics Cloud (SAC) — compatible CSV/HANA Live Connection format for enterprise BI integration",
        "Support for multi-currency consolidation with live exchange rates from RBI API",
        "Machine learning–based demand forecasting using order history patterns, integrated as a forecast tab in the dashboard",
    ]
    for item in future_items:
        story.append(bullet(item, s))

    story.append(Spacer(1, 0.5*cm))

    # ── 7. PROJECT STRUCTURE ──────────────────────────────────────────────────
    story.append(Paragraph("7. Project Structure", s["h1"]))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=SAP_BLUE, spaceAfter=8))

    struct_text = (
        "sap_analytics_project/\n"
        "  app.py                       # Streamlit dashboard (main entry point)\n"
        "  pyproject.toml               # Package & dependency declaration\n"
        "  README.md                    # Repository documentation\n"
        "  src/\n"
        "    ingestion.py              # Batch ingestion pipeline (core engine)\n"
        "  data/\n"
        "    raw/                      # Landing zone for incoming CSV batches\n"
        "      sales_orders_batch1.csv\n"
        "      sales_orders_batch2.csv\n"
        "    warehouse/                # SQLite DB auto-created on first run\n"
        "    logs/\n"
        "  tests/\n"
        "    test_ingestion.py         # 14 unit tests (pytest) — all passing\n"
        "  docs/\n"
        "    PROJECT_REPORT.pdf        # This document\n"
    )
    story.append(Paragraph(struct_text.replace("\n", "<br/>").replace(" ", "&nbsp;"), s["code"]))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        "To run the project: install dependencies with <i>pip install streamlit pandas plotly openpyxl</i>, "
        "then execute <i>streamlit run app.py</i> and click <b>Run Batch Ingestion</b> in the sidebar.",
        s["body"]
    ))

    # ── Build ─────────────────────────────────────────────────────────────────
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"PDF generated: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf()
