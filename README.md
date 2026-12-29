# LogiTrack — Logistics Analytics & Streamlit Dashboard

An end-to-end logistics analytics project combining **MySQL**, **Python (pandas, SQLAlchemy, SciPy)**, **Plotly**, and an interactive **Streamlit** dashboard with a light glassmorphism theme.

---

## Project Overview

LogiTrack analyzes shipment, delivery, driver, vehicle, warehouse, route, and customer feedback data across **7 relational MySQL tables**. It covers the full analytics workflow from data cleaning and feature engineering to statistical testing, SQL analytics, and an interactive web dashboard.

### Key Features
- **7-table relational MySQL schema** with primary and foreign key constraints
- **Feature engineering** (`experience_level`, `distance_category`, `weight_category`, `delivery_days`, `is_delayed`, `delivery_month`, `delivery_day_of_week`, `delivery_hour`)
- **10 core analytical SQL queries** using joins, subqueries, CTEs, window functions, `GROUP BY`/`HAVING`, and aggregations
- **Interactive 7-tab Streamlit dashboard** connected live to MySQL:
  1. **Business Overview** — 5 dynamic KPI cards, status share, warehouse delays
  2. **Delivery Analysis** — status distribution, delay by route type, monthly trends, warehouse delays
  3. **Driver Performance** — top 10 drivers, experience vs. rating, workload distribution
  4. **Vehicle & Route Analysis** — fleet utilization, route comparison, distance vs. delay
  5. **Customer Feedback** — rating distribution, rating by status, rating trends over time
  6. **SQL Queries** — all 10 queries in expandable sections with live MySQL result tables
  7. **Business Insights** — dynamic *Observation → Interpretation → Business Impact* cards
- **Sidebar filters** (Month, Delivery Status, Warehouse, Route Type, Driver, Vehicle Type) that update KPIs, charts, and insights across all tabs
- **One-click CSV export** for the currently filtered dataset

---

## Folder Structure

```text
logitrack/
├── .streamlit/
│   ├── config.toml            # Forces light base theme for glassmorphism UI
│   └── secrets.toml           # Local MySQL credentials (ignored by Git)
├── dashboard/
│   └── app.py                 # 7-tab Streamlit dashboard
├── data/
│   ├── raw/                   # Original CSV files
│   └── cleaned/               # Cleaned & featured CSV files
├── notebooks/                 # Cleaning, EDA, feature engineering & SciPy tests
├── sql/
│   ├── schema.sql             # Database & 7-table schema
│   └── analysis_queries.sql   # 10 core SQL analytical queries
├── src/
│   └── load_to_sql.py         # Script to load CSVs into MySQL
├── .gitignore
├── README.md
└── requirements.txt