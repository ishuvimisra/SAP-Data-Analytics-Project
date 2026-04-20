# SAP Data Analytics — Batch Ingestion & Sales Dashboard

**KIIT University | Capstone Project | SAP Data Analytics 2025–26**

> An end-to-end SAP Sales Order Analytics solution: CSV batch ingestion pipeline → SQLite data warehouse → interactive Streamlit dashboard.

---

## 📌 Problem Statement

SAP SD (Sales & Distribution) generates large volumes of sales order data across regions, plants, and customer segments. Manually analyzing this data is time-consuming and error-prone. This project automates the ingestion, validation, and visualization of SAP sales order data to help business analysts quickly identify revenue trends, delivery bottlenecks, and top-performing customers.

---

## 🚀 Features

### Data Pipeline
- Batch CSV ingestion from a `data/raw/` landing folder
- Business rule validation (date formats, numeric fields, controlled vocabularies)
- Auto-derivation of `total_amount`, `order_year`, `order_month`, `order_quarter`
- Clean records loaded into SQLite warehouse; rejected records logged separately
- Full batch audit trail per run

### Dashboard (Streamlit)
- **KPI Cards**: Total Revenue, Orders, Avg Order Value, Billing Rate, Delivery Rate
- **Revenue Trends**: Monthly bar chart + quarterly dual-axis chart
- **Regional Analysis**: Donut chart breakdown
- **Top Customers & Materials**: Horizontal bar charts
- **Fulfilment Analysis**: Delivery & billing status pies + plant revenue
- **Filters**: Region, Quarter, Plant, Delivery Status
- **Audit Log**: Batch run history + rejected records viewer

---

## 🛠 Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| Dashboard | Streamlit 1.32+ |
| Charts | Plotly 5.x |
| Warehouse | SQLite 3 |
| Data Processing | Pandas 2.x |
| Package Mgmt | pyproject.toml / pip |

---

## 📁 Repository Layout

```
sap_analytics_project/
├── app.py                          # Main Streamlit dashboard
├── pyproject.toml                  # Dependencies
├── README.md
├── src/
│   └── ingestion.py               # Batch ingestion pipeline
├── data/
│   ├── raw/                       # Drop CSV files here
│   │   ├── sales_orders_batch1.csv
│   │   └── sales_orders_batch2.csv
│   ├── warehouse/                 # SQLite DB auto-created here
│   └── logs/
├── tests/
│   └── test_ingestion.py
└── docs/
    └── PROJECT_REPORT.pdf
```

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install streamlit pandas plotly openpyxl
```

### 2. Run the dashboard
```bash
streamlit run app.py
```

### 3. Load data
Click **▶ Run Batch Ingestion** in the sidebar. The pipeline will process all CSVs in `data/raw/` and populate the dashboard.

---

## 📊 Data Model

**`sales_orders_fact`** — Core warehouse table
| Column | Description |
|--------|-------------|
| order_id | SAP Sales Order number (PK) |
| order_date | Order creation date |
| order_year/month/quarter | Derived time dimensions |
| customer_id / customer_name | Customer master data |
| region | Sales region (North/South/East/West) |
| material_code / material_desc | Product master |
| quantity, unit_price, total_amount | Order line financials |
| sales_org, distribution_channel, plant | SAP org structure |
| delivery_status, billing_status | Fulfilment KPIs |
| batch_name | Traceability back to source file |

**`batch_runs`** — Audit log per ingestion run

**`rejected_records`** — Data quality log for failed rows

---

## 🎯 Unique Points

1. **Real SAP data model**: Uses actual SAP SD fields (Sales Org, Distribution Channel, Plant) — not a generic CSV dashboard
2. **Business rule validation**: 6 validation checks mirroring SAP data entry rules
3. **Full audit trail**: Every batch run is logged with row-level rejection reasons
4. **Indian enterprise context**: Sample data features Indian blue-chip companies (Tata, Infosys, Mahindra, NTPC, etc.)
5. **Scalable architecture**: `src/ingestion.py` is fully decoupled from the UI — can be scheduled as a cron job

---

## 🔮 Future Improvements

- Connect directly to SAP HANA Cloud via SAP JDBC/ODBC drivers
- Add OData API layer for real-time SAP S/4HANA integration
- Role-based access (Sales Manager vs Finance Analyst views)
- Email alerts for low delivery rates or billing gaps
- Export to SAP Analytics Cloud–compatible format

---

*Individual project — KIIT University Capstone 2025–26*
