import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# -- 1. Page Setup --
st.set_page_config(
    page_title = "LogiTrack Analytics Dashboard",
    page_icon = "🚛",
    layout = "wide"
)

# Adding smooth transitions and theme
st.markdown("""
<style>
/* 1. Soft, eye-friendly ambient gradient background */
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(at 10% 15%, rgba(165, 196, 255, 0.38) 0px, transparent 50%),
        radial-gradient(at 88% 12%, rgba(173, 232, 218, 0.36) 0px, transparent 48%),
        radial-gradient(at 75% 88%, rgba(216, 196, 255, 0.30) 0px, transparent 52%),
        linear-gradient(135deg, #eef3f9 0%, #f5f7fb 50%, #edf4f4 100%);
    background-attachment: fixed;
    color: #1e293b;
}

/* Transparent top header bar so gradient flows seamlessly */
[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.0);
}

/* 2. Frosted glass sidebar */
[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.45) !important;
    backdrop-filter: blur(18px) saturate(160%);
    -webkit-backdrop-filter: blur(18px) saturate(160%);
    border-right: 1px solid rgba(255, 255, 255, 0.65);
    box-shadow: 4px 0 24px rgba(30, 41, 59, 0.04);
}

/* 3. Smooth fade-up animation when switching tabs or loading */
@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

[data-testid="stTabs"] [role="tabpanel"] {
    animation: fadeUp 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}

/* 4. Frosted glass KPI cards with smooth hover lift */
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.55);
    backdrop-filter: blur(14px) saturate(150%);
    -webkit-backdrop-filter: blur(14px) saturate(150%);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(30, 41, 59, 0.06);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.28s ease,
                background 0.28s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    background: rgba(255, 255, 255, 0.72);
    box-shadow: 0 14px 32px rgba(30, 41, 59, 0.10);
}

[data-testid="stMetricLabel"] {
    color: #475569 !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #0f172a !important;
}

/* 5. Frosted glass cards around Plotly charts */
[data-testid="stPlotlyChart"] {
    background: rgba(255, 255, 255, 0.48);
    backdrop-filter: blur(14px) saturate(150%);
    -webkit-backdrop-filter: blur(14px) saturate(150%);
    border: 1px solid rgba(255, 255, 255, 0.75);
    border-radius: 18px;
    padding: 10px 12px 4px 12px;
    box-shadow: 0 8px 24px rgba(30, 41, 59, 0.05);
    transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.3s ease;
}

[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 30px rgba(30, 41, 59, 0.09);
}

/* 6. Smooth glassmorphic tab pills */
button[data-baseweb="tab"] {
    border-radius: 10px 10px 0 0;
    padding: 8px 14px;
    color: #475569 !important;
    transition: background 0.25s ease, color 0.25s ease, transform 0.2s ease;
}

button[data-baseweb="tab"]:hover {
    background: rgba(255, 255, 255, 0.45);
    color: #0f172a !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    background: rgba(255, 255, 255, 0.65);
    color: #1d4ed8 !important;
    font-weight: 600;
}

/* Subtle glass code block for Tab 6 (SQL Queries) */
[data-testid="stCodeBlock"] {
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 6px 20px rgba(30, 41, 59, 0.06);
}

/* Force dark text everywhere (overrides Streamlit dark mode) */
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] span,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stMarkdownContainer"] {
    color: #0f172a !important;
}

/* Slightly softer dark gray for captions & helper text */
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #334155 !important;
}

/* Sidebar text & filter labels */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #1e293b !important;
}

/* Selected filter chips inside sidebar multiselect */
[data-testid="stSidebar"] [data-baseweb="tag"] {
    background-color: rgba(79, 124, 172, 0.18) !important;
    border: 1px solid rgba(79, 124, 172, 0.35) !important;
}

[data-testid="stSidebar"] [data-baseweb="tag"] span {
    color: #0f172a !important;
}

/* KPI card text */
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] {
    color: #334155 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #0f172a !important;
}

</style>
""", unsafe_allow_html=True)

# Styling the charts
GLASS_COLORS = ["#4f7cac", "#56a3a6", "#7c6fa6", "#e09f7d", "#6b9080", "#84a59d"]

def glass_fig(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#0f172a", family="sans-serif"),
        title_font=dict(size=15, color="#0f172a"),
        legend=dict(font=dict(color="#0f172a", size=12)),
        margin=dict(l=20, r=20, t=48, b=24),
        colorway=GLASS_COLORS,
        transition=dict(duration=450, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(100, 116, 139, 0.16)",
        zeroline=False,
        tickfont=dict(color="#1e293b", size=11),
        title_font=dict(color="#0f172a", size=12),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(100, 116, 139, 0.16)",
        zeroline=False,
        tickfont=dict(color="#1e293b", size=11),
        title_font=dict(color="#0f172a", size=12),
    )
    return fig


# -- 2. Database Connection --
DB_USER = st.secrets["mysql"]["user"]
DB_PASS = quote_plus(st.secrets["mysql"]["password"])  # safely handles @, #, etc.
DB_HOST = st.secrets["mysql"]["host"]
DB_PORT = st.secrets["mysql"]["port"]
DB_NAME = st.secrets["mysql"]["database"]

@st.cache_resource
def get_engine():
    return create_engine(
        f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

engine = get_engine()

# Helper function to run any SQL query and return a DataFrame
@st.cache_data(ttl=600)
def run_query(query, params=None):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn, params=params or {})

# Calendar order list so that months and days will not sort alphabetically
MONTH_ORDER = [
    'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'
]

DAY_ORDER = [
    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
]

# -- 3. Load filter options from SQL --
months_list = run_query(
    "SELECT DISTINCT delivery_month FROM deliveries WHERE delivery_month IS NOT NULL"
)["delivery_month"].tolist()
months_list = [m for m in MONTH_ORDER if m in months_list]

status_list = run_query(
    "SELECT DISTINCT status FROM deliveries WHERE status IS NOT NULL ORDER BY status"
)["status"].tolist()

warehouse_list = run_query(
    "SELECT DISTINCT name FROM warehouses WHERE name IS NOT NULL ORDER BY name"
)["name"].tolist()

route_type_list = run_query(
    "SELECT DISTINCT route_type FROM routes WHERE route_type IS NOT NULL ORDER BY route_type"
)["route_type"].tolist()

driver_list = run_query(
    "SELECT DISTINCT name FROM drivers WHERE name IS NOT NULL ORDER BY name"
)["name"].tolist()

vehicle_type_list = run_query(
    "SELECT DISTINCT vehicle_type FROM vehicles WHERE vehicle_type IS NOT NULL ORDER BY vehicle_type"
)["vehicle_type"].tolist()


# -- 4. Sidebar Filters --
st.sidebar.header("🔎")
st.sidebar.caption("Slections will update the KPIs and charts across all the tabs")


sel_months = st.sidebar.multiselect("Month", months_list, default=months_list)
sel_status = st.sidebar.multiselect("Delivery Status", status_list, default=status_list)
sel_warehouses = st.sidebar.multiselect("Warehouse", warehouse_list, default=warehouse_list)
sel_routes = st.sidebar.multiselect("Route Type", route_type_list, default=route_type_list)
sel_drivers = st.sidebar.multiselect("Driver", driver_list, default=driver_list)
sel_vehicles = st.sidebar.multiselect("Vehicle Type", vehicle_type_list, default=vehicle_type_list)

# Build dynamic SQL WHERE clause safely
def build_where_clause():
    conditions = []
    params = {}

    if sel_months:
        keys = [f"m{i}" for i in range(len(sel_months))]
        conditions.append(f"d.delivery_month IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, sel_months)))
    else:
        conditions.append("1=0")

    if sel_status:
        keys = [f"s{i}" for i in range(len(sel_status))]
        conditions.append(f"d.status IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, sel_status)))
    else:
        conditions.append("1=0")

    if sel_warehouses:
        keys = [f"w{i}" for i in range(len(sel_warehouses))]
        conditions.append(f"w.name IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, sel_warehouses)))
    else:
        conditions.append("1=0")

    if sel_routes:
        keys = [f"r{i}" for i in range(len(sel_routes))]
        conditions.append(f"r.route_type IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, sel_routes)))
    else:
        conditions.append("1=0")

    if sel_drivers:
        keys = [f"dr{i}" for i in range(len(sel_drivers))]
        conditions.append(f"dr.name IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, sel_drivers)))
    else:
        conditions.append("1=0")

    if sel_vehicles:
        keys = [f"v{i}" for i in range(len(sel_vehicles))]
        conditions.append(f"v.vehicle_type IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, sel_vehicles)))
    else:
        conditions.append("1=0")

    return "WHERE " + " AND ".join(conditions), params

where_sql, params = build_where_clause()

# Single filtered dataset pulled directly from MySQL
base_query = f"""
SELECT
    s.shipment_id,
    s.shipment_dt,
    s.weight_kg,
    s.priority,
    s.weight_category,
    d.delivery_id,
    d.actual_dt,
    d.status,
    d.delay_hours,
    d.delivery_days,
    d.is_delayed,
    d.delivery_month,
    d.delivery_day_of_week,
    d.delivery_hour,
    w.name AS warehouse_name,
    w.city AS warehouse_city,
    dr.driver_id,
    dr.name AS driver_name,
    dr.experience,
    dr.experience_level,
    v.vehicle_id,
    v.vehicle_type,
    v.capacity_kg,
    v.fuel_type,
    r.route_id,
    r.route_type,
    r.distance_km,
    f.rating AS customer_rating,
    f.feedback_dt
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN warehouses w ON s.warehouse_id = w.warehouse_id
LEFT JOIN drivers dr ON s.driver_id = dr.driver_id
LEFT JOIN vehicles v ON s.vehicle_id = v.vehicle_id
LEFT JOIN routes r ON s.route_id = r.route_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
{where_sql}
"""

with st.spinner("Loading filtered data..."):
    df = run_query(base_query, params)


# --- 5. Main Header and Tabs ---
st.title("🚚 LogiTrack Logistics Analytics Dashboard")
st.caption("Connected live to MySQL • Use the sidebar filters to explore the data")

if df.empty:
    st.warning("No records match the selected filters. Please select at least one option in each filter.")
    st.stop()

st.sidebar.divider()
st.sidebar.download_button(
    label="📥 Download Filtered CSV",
    data= df.to_csv(index=False).encode("utf-8"),
    file_name="logitrack_filtered_data.csv",
    mime="text/csv",
)

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Business Overview",
    "📦 Delivery Analysis",
    "👨‍✈️ Driver Performance",
    "🚛 Vehicle & Route Analysis",
    "⭐ Customer Feedback",
    "🗄️ SQL Queries",
    "💡 Business Insights"
])

# ... TAB 01 - BUSINESS OVERVIEW ...
with tab1:
    st.subheader("Key Performance Indicators")

    total_shipments = df["shipment_id"].nunique()
    total_deliveries = df["delivery_id"].dropna().nunique()

    valid_delays = df.loc[df["delay_hours"].notna() & (df["delay_hours"] >= 0), "delay_hours"]
    avg_delay = valid_delays.mean() if not valid_delays.empty else 0.0

    valid_ratings = df["customer_rating"].dropna()
    avg_rating = valid_ratings.mean() if not valid_ratings.empty else 0.0

    unique_del = df.drop_duplicates(subset=["delivery_id"]).dropna(subset=["delivery_id"])
    success_count = ((unique_del["status"] == "Delivered") | (unique_del["delay_hours"] <= 0)).sum()
    success_rate = (success_count / len(unique_del) * 100) if len(unique_del) > 0 else 0.0

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Shipments", f"{total_shipments:,}")
    c2.metric("Total Deliveries", f"{total_deliveries:,}")
    c3.metric("Avg Delay Hours", f"{avg_delay:.2f} hrs")
    c4.metric("Avg Customer Rating", f"{avg_rating:.2f} / 5")
    c5.metric("Delivery Success Rate", f"{success_rate:.1f}%")

    st.caption(
        "**KPI Rules:** **Avg Delay Hours** averages `delay_hours >= 0` (ignoring `NULL` and negative values). "
        "**Delivery Success Rate** is `(Delivered OR delay_hours <= 0) / Total Deliveries × 100` "
        "(displays `0.0%` if filtered deliveries are 0). **Avg Customer Rating** ignores `NULL` ratings."
    )

    st.divider()
    st.subheader("Snapshot Preview (Filtered Data)")
    col_a, col_b = st.columns(2)

    with col_a:
        status_cnt = unique_del["status"].value_counts().reset_index()
        status_cnt.columns = ["status", "count"]
        fig = px.pie(status_cnt, names="status", values="count", title="Delivery Status Share", hole=0.4)
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)
    with col_b:
        wh_delay = unique_del.groupby("warehouse_name", as_index=False)["delay_hours"].mean().round(2)
        fig = px.bar(wh_delay.sort_values("delay_hours", ascending=False),
                     x="warehouse_name", y="delay_hours", title="Average Delay Hours by Warehouse",
                     labels={"warehouse_name": "Warehouse", "delay_hours": "Avg Delay (hrs)"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

# ... TAB 02 - DELIVERY ANALYSIS ...
with tab2:
    st.subheader("Delivery Performance Deep Dive")
    del_df = df.drop_duplicates(subset=["delivery_id"]).dropna(subset=["delivery_id"])

    col1, col2 = st.columns(2)
    with col1:
        st_df = del_df["status"].value_counts().reset_index()
        st_df.columns = ["status", "deliveries"]
        fig = px.bar(st_df, x="status", y="deliveries", color="status",
                     title="Delivery Status Distribution",
                     labels={"status": "Status", "deliveries": "Number of Deliveries"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)
    with col2:
        rt_delay = del_df.groupby("route_type", as_index=False)["delay_hours"].mean().round(2)
        fig = px.bar(rt_delay, x="route_type", y="delay_hours", color="route_type",
                     title="Average Delay by Route Type",
                     labels={"route_type": "Route Type", "delay_hours": "Avg Delay (hrs)"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

    col3, col4 = st.columns(2)
    with col3:
        m_df = del_df.groupby("delivery_month", as_index=False)["delivery_id"].count()
        m_df.columns = ["delivery_month", "deliveries"]
        m_df["delivery_month"] = pd.Categorical(m_df["delivery_month"], categories=MONTH_ORDER, ordered=True)
        m_df = m_df.sort_values("delivery_month")
        fig = px.line(m_df, x="delivery_month", y="deliveries", markers=True,
                      title="Monthly Delivery Trends",
                      labels={"delivery_month": "Month", "deliveries": "Deliveries"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

    with col4:
        wh_df = del_df.groupby("warehouse_name", as_index=False)["delay_hours"].mean().round(2)
        fig = px.bar(wh_df.sort_values("delay_hours", ascending=False),
                     x="warehouse_name", y="delay_hours",
                     title="Average Delay by Warehouse",
                     labels={"warehouse_name": "Warehouse", "delay_hours": "Avg Delay (hrs)"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

# ... TAB 03 - DRIVER PERFORMANCE ...
with tab3:
    st.subheader("Driver Performance & Workload")

    drv_df = df.groupby(["driver_id", "driver_name", "experience", "experience_level"], as_index=False).agg(
        total_deliveries=("delivery_id", "nunique"),
        avg_rating=("customer_rating", "mean"),
        avg_delay=("delay_hours", "mean")
    ).round(2)

    col1, col2 = st.columns(2)
    with col1:
        top10 = drv_df.dropna(subset=["avg_rating"]).sort_values(
            ["avg_rating", "avg_delay"], ascending=[False, True]
        ).head(10)
        fig = px.bar(top10, x="avg_rating", y="driver_name", orientation="h",
                     title="Top 10 Drivers by Customer Rating",
                     labels={"avg_rating": "Avg Rating", "driver_name": "Driver"})
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

    with col2:
        fig = px.scatter(drv_df.dropna(subset=["avg_rating"]),
                         x="experience", y="avg_rating", size="total_deliveries",
                         color="experience_level", hover_name="driver_name",
                         title="Driver Experience vs. Rating",
                         labels={"experience": "Experience (Years)", "avg_rating": "Avg Rating"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

    st.divider()
    fig = px.bar(drv_df.sort_values("total_deliveries", ascending=False).head(20),
                 x="driver_name", y="total_deliveries", color="experience_level",
                 title="Driver Workload Distribution (Top 20 Drivers by Deliveries)",
                 labels={"driver_name": "Driver", "total_deliveries": "Deliveries"})
    st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)


# ... TAB 04 - VEHICLE & ROUTE ANALYSIS ...
with tab4:
    st.subheader("Fleet Utilization & Route Efficiency")
    del_df = df.drop_duplicates(subset=["delivery_id"]).dropna(subset=["delivery_id"])

    col1, col2 = st.columns(2)
    with col1:
        veh_df = df.groupby("vehicle_type", as_index=False).agg(
            total_shipments=("shipment_id", "nunique"),
            avg_weight=("weight_kg", "mean")
        ).round(2)
        fig = px.bar(veh_df, x="vehicle_type", y="total_shipments", color="vehicle_type",
                     title="Vehicle Utilization (Shipments by Vehicle Type)",
                     labels={"vehicle_type": "Vehicle Type", "total_shipments": "Shipments"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

    with col2:
        rt_comp = del_df.groupby("route_type", as_index=False).agg(
            avg_delay=("delay_hours", "mean"),
            deliveries=("delivery_id", "count")
        ).round(2)
        fig = px.bar(rt_comp, x="route_type", y="avg_delay", text="deliveries",
                     color="route_type", title="Route Performance Comparison (Label = Delivery Count)",
                     labels={"route_type": "Route Type", "avg_delay": "Avg Delay (hrs)"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

    st.divider()
    dist_df = del_df.dropna(subset=["distance_km", "delay_hours"])
    fig = px.scatter(dist_df, x="distance_km", y="delay_hours", color="route_type",
                     opacity=0.6, title="Distance vs. Delay Hours Analysis",
                     labels={"distance_km": "Distance (km)", "delay_hours": "Delay Hours"})
    st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

# ... TAB 05 - CUSTOMER FEEDBACK ...
with tab5:
    st.subheader("Customer Ratings & Sentiment")
    fb_df = df.dropna(subset=["customer_rating"])

    if fb_df.empty:
        st.info("No customer feedback ratings available for the current filters.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            r_dist = fb_df["customer_rating"].value_counts().sort_index().reset_index()
            r_dist.columns = ["rating", "count"]
            fig = px.bar(r_dist, x="rating", y="count", title="Rating Distribution (1–5)",
                         labels={"rating": "Customer Rating", "count": "Feedback Count"})
            st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

        with col2:
            r_stat = fb_df.groupby("status", as_index=False)["customer_rating"].mean().round(2)
            fig = px.bar(r_stat, x="status", y="customer_rating", color="status",
                         title="Average Rating by Delivery Status",
                         labels={"status": "Delivery Status", "customer_rating": "Avg Rating"})
            st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

        st.divider()
        r_trend = fb_df.groupby("delivery_month", as_index=False)["customer_rating"].mean().round(2)
        r_trend["delivery_month"] = pd.Categorical(r_trend["delivery_month"], categories=MONTH_ORDER, ordered=True)
        r_trend = r_trend.sort_values("delivery_month")
        fig = px.line(r_trend, x="delivery_month", y="customer_rating", markers=True,
                      title="Customer Rating Trends Over Time",
                      labels={"delivery_month": "Month", "customer_rating": "Avg Rating"})
        st.plotly_chart(glass_fig(fig), use_container_width=True, theme=None)

# ... TAB 06 - SQL QUERIES (All 10 Core Queries) ...
with tab6:
    st.subheader("🗄️ 10 Core SQL Analytical Queries (Live from MySQL)")
    st.caption(
        "Click any query below to inspect the SQL code and view its live result table from MySQL. "
        "Note: these queries run against the full database tables (independent of sidebar filters)."
    )

    sql_queries = {
        "1. Overall Delivery Performance": """
SELECT
    COUNT(DISTINCT s.shipment_id) AS total_shipments,
    COUNT(DISTINCT d.delivery_id) AS total_deliveries,
    ROUND(AVG(CASE WHEN d.delay_hours >= 0 THEN d.delay_hours END), 2) AS avg_delay_hours,
    ROUND(AVG(f.rating), 2) AS avg_customer_rating,
    ROUND(
        100.0 * SUM(CASE WHEN d.status = 'Delivered' OR d.delay_hours <= 0 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(d.delivery_id), 0),
        2
    ) AS delivery_success_rate_pct
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id;
""",

        "2. Average Delay by Route Type": """
SELECT
    r.route_type,
    COUNT(d.delivery_id) AS total_deliveries,
    ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours
FROM deliveries d
INNER JOIN shipments s ON d.shipment_id = s.shipment_id
INNER JOIN routes r ON s.route_id = r.route_id
WHERE d.delay_hours IS NOT NULL
GROUP BY r.route_type
HAVING COUNT(d.delivery_id) >= 5
ORDER BY avg_delay_hours DESC;
""",

        "3. Top Performing Drivers": """
WITH driver_stats AS (
    SELECT
        dr.driver_id,
        dr.name AS driver_name,
        dr.experience,
        COUNT(d.delivery_id) AS total_deliveries,
        ROUND(AVG(f.rating), 2) AS avg_customer_rating,
        ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours
    FROM drivers dr
    INNER JOIN shipments s ON dr.driver_id = s.driver_id
    INNER JOIN deliveries d ON s.shipment_id = d.shipment_id
    LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
    GROUP BY dr.driver_id, dr.name, dr.experience
    HAVING COUNT(d.delivery_id) >= 5
)
SELECT
    driver_id,
    driver_name,
    experience,
    total_deliveries,
    avg_customer_rating,
    avg_delay_hours,
    RANK() OVER (ORDER BY avg_customer_rating DESC, avg_delay_hours ASC) AS performance_rank
FROM driver_stats
ORDER BY performance_rank ASC
LIMIT 10;
""",

        "4. Delivery Performance by Warehouse": """
SELECT
    w.warehouse_id,
    w.name AS warehouse_name,
    w.city,
    COUNT(d.delivery_id) AS total_deliveries,
    ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours,
    ROUND(
        100.0 * SUM(CASE WHEN d.delay_hours <= 0 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(d.delivery_id), 0),
        2
    ) AS on_time_pct
FROM warehouses w
LEFT JOIN shipments s ON w.warehouse_id = s.warehouse_id
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
GROUP BY w.warehouse_id, w.name, w.city
ORDER BY on_time_pct DESC;
""",

        "5. Monthly Delivery Trends": """
SELECT
    delivery_month,
    COUNT(delivery_id) AS total_deliveries,
    SUM(CASE WHEN delay_hours > 0 THEN 1 ELSE 0 END) AS delayed_deliveries,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours
FROM deliveries
WHERE delivery_month IS NOT NULL
GROUP BY delivery_month
ORDER BY FIELD(
    delivery_month,
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
);
""",

        "6. Vehicle Utilization": """
SELECT
    v.vehicle_type,
    COUNT(DISTINCT v.vehicle_id) AS vehicle_count,
    COUNT(s.shipment_id) AS total_shipments,
    ROUND(AVG(s.weight_kg), 2) AS avg_weight_kg,
    ROUND(AVG(v.capacity_kg), 2) AS avg_capacity_kg,
    ROUND(
        100.0 * COUNT(s.shipment_id)
        / NULLIF((SELECT COUNT(*) FROM shipments), 0),
        2
    ) AS share_of_shipments_pct
FROM vehicles v
LEFT JOIN shipments s ON v.vehicle_id = s.vehicle_id
GROUP BY v.vehicle_type
ORDER BY total_shipments DESC;
""",

        "7. Rating by Delivery Status": """
SELECT
    d.status,
    COUNT(f.rating) AS rating_count,
    ROUND(AVG(f.rating), 2) AS avg_rating,
    MIN(f.rating) AS min_rating,
    MAX(f.rating) AS max_rating
FROM deliveries d
INNER JOIN feedback f ON d.delivery_id = f.delivery_id
WHERE f.rating IS NOT NULL
GROUP BY d.status
ORDER BY avg_rating DESC;
""",

        "8. Delay Analysis by Distance Category": """
WITH route_delays AS (
    SELECT
        CASE
            WHEN r.distance_km <= 100 THEN 'Short'
            WHEN r.distance_km <= 300 THEN 'Medium'
            WHEN r.distance_km <= 700 THEN 'Long'
            ELSE 'Very Long'
        END AS distance_category,
        d.delay_hours
    FROM deliveries d
    INNER JOIN shipments s ON d.shipment_id = s.shipment_id
    INNER JOIN routes r ON s.route_id = r.route_id
    WHERE r.distance_km IS NOT NULL
      AND d.delay_hours IS NOT NULL
)
SELECT
    distance_category,
    COUNT(*) AS total_deliveries,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(MAX(delay_hours), 2) AS max_delay_hours
FROM route_delays
GROUP BY distance_category
ORDER BY avg_delay_hours DESC;
""",

        "9. Driver Performance by Experience Level": """
SELECT
    dr.experience_level,
    COUNT(DISTINCT dr.driver_id) AS driver_count,
    COUNT(d.delivery_id) AS total_deliveries,
    ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours,
    ROUND(AVG(f.rating), 2) AS avg_customer_rating
FROM drivers dr
LEFT JOIN shipments s ON dr.driver_id = s.driver_id
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
WHERE dr.experience_level IS NOT NULL
GROUP BY dr.experience_level
ORDER BY avg_customer_rating DESC;
""",

        "10. Day of Week Analysis": """
SELECT
    delivery_day_of_week,
    COUNT(delivery_id) AS total_deliveries,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(
        100.0 * COUNT(delivery_id) / SUM(COUNT(delivery_id)) OVER (),
        2
    ) AS pct_of_total_deliveries
FROM deliveries
WHERE delivery_day_of_week IS NOT NULL
GROUP BY delivery_day_of_week
ORDER BY FIELD(
    delivery_day_of_week,
    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
);
""",
    }

    for title, query in sql_queries.items():
        with st.expander(title):
            st.code(query.strip(), language="sql")
            try:
                result_df = run_query(query)
                st.dataframe(result_df, use_container_width=True)
            except Exception as e:
                st.error(f"Could not run query: {e}")

# ... TAB 07 - BUSINESS INSIGHTS ...
with tab7:
    st.subheader("💡 Business Insights (Observation → Interpretation → Business Impact)")
    st.caption("Generated dynamically from the currently filtered data. Adjust sidebar filters to inspect specific slices.")

    del_df = df.drop_duplicates(subset=["delivery_id"]).dropna(subset=["delivery_id"])
    fb_df = df.dropna(subset=["customer_rating"])

    # Compute key figures safely
    valid_delays = del_df.loc[del_df["delay_hours"].notna() & (del_df["delay_hours"] >= 0), "delay_hours"]
    overall_delay = valid_delays.mean() if not valid_delays.empty else 0.0

    rt_delay = del_df.groupby("route_type", as_index=False)["delay_hours"].mean().dropna()
    worst_route = rt_delay.sort_values("delay_hours", ascending=False).iloc[0] if not rt_delay.empty else None

    wh_delay = del_df.groupby("warehouse_name", as_index=False)["delay_hours"].mean().dropna()
    worst_wh = wh_delay.sort_values("delay_hours", ascending=False).iloc[0] if not wh_delay.empty else None

    delayed_fb = fb_df.loc[fb_df["status"] == "Delayed", "customer_rating"]
    delivered_fb = fb_df.loc[fb_df["status"] == "Delivered", "customer_rating"]
    delayed_avg = delayed_fb.mean() if not delayed_fb.empty else None
    delivered_avg = delivered_fb.mean() if not delivered_fb.empty else None

    veh_share = df.groupby("vehicle_type")["shipment_id"].nunique()
    top_veh = veh_share.idxmax() if not veh_share.empty else "N/A"
    top_veh_pct = (veh_share.max() / veh_share.sum() * 100) if veh_share.sum() > 0 else 0.0

    # Insight Cards
    def insight_card(title, obs, interp, impact):
        with st.container(border=True):
            st.markdown(f"#### {title}")
            st.markdown(f"**Observation:** {obs}")
            st.markdown(f"**Interpretation:** {interp}")
            st.markdown(f"**Business Impact:** {impact}")

    # 1. Delivery Performance
    if worst_route is not None:
        insight_card(
            "1. Delivery Performance & Route Bottlenecks",
            f"Average delay across filtered deliveries is **{overall_delay:.2f} hrs**, with **{worst_route['route_type']}** routes recording the highest average delay (**{worst_route['delay_hours']:.2f} hrs**).",
            "Scheduling buffers, distance, or transit conditions on this route type are creating consistent delays compared to other tiers.",
            "Tightening route planning and assigning priority fleet capacity to this route type can meaningfully lift on-time delivery rates."
        )

    # 2. Customer Satisfaction
    if delayed_avg is not None and delivered_avg is not None:
        insight_card(
            "2. Customer Satisfaction",
            f"`Delayed` deliveries average a **{delayed_avg:.2f} / 5** rating compared to **{delivered_avg:.2f} / 5** for `Delivered` orders.",
            "Delivery punctuality directly shapes how customers score their overall experience.",
            "Prioritizing on-time completion for at-risk shipments helps protect customer retention and reduce complaint volume."
        )
    else:
        insight_card(
            "2. Customer Satisfaction",
            "Both `Delayed` and `Delivered` feedback ratings are not present in the current filter slice.",
            "Widen the Delivery Status filter to compare rating differences across statuses.",
            "Comparing delayed vs. on-time ratings helps quantify how strongly punctuality affects satisfaction."
        )

    # 3. Driver Efficiency
    drv_perf = df.groupby("experience_level", as_index=False).agg(
        avg_rating=("customer_rating", "mean"),
        avg_delay=("delay_hours", "mean")
    ).dropna(subset=["avg_rating"])
    if not drv_perf.empty:
        best_lvl = drv_perf.sort_values("avg_rating", ascending=False).iloc[0]
        insight_card(
            "3. Driver Efficiency by Experience",
            f"**{best_lvl['experience_level']}** drivers currently lead with an average customer rating of **{best_lvl['avg_rating']:.2f} / 5** and **{best_lvl['avg_delay']:.2f} hrs** average delay.",
            "Driver experience and route familiarity play a visible role in consistency and customer satisfaction.",
            "Assigning high-priority or delay-prone routes to top-performing tiers while mentoring junior drivers can stabilize SLA performance."
        )

    # 4. Vehicle Utilization
    insight_card(
        "4. Vehicle Utilization",
        f"**{top_veh}** handles **{top_veh_pct:.1f}%** of all filtered shipments.",
        "Fleet workload is concentrated on this vehicle category relative to the rest of the fleet.",
        "Balancing shipment assignments against vehicle capacity and distance can reduce maintenance strain and optimize fuel cost."
    )

    # 5. Warehouse Bottleneck
    if worst_wh is not None:
        insight_card(
            "5. Warehouse Operations",
            f"**{worst_wh['warehouse_name']}** shows the highest average delay at **{worst_wh['delay_hours']:.2f} hrs**.",
            "Dispatch congestion, staffing gaps, or staging delays at this hub are likely slowing outbound flow.",
            "Reviewing shift schedules and pre-staging high-volume shipments at this warehouse can cut downstream delays."
        )
