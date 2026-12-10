import io
from datetime import date

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Inventory Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: #111827;
        border: 1px solid #263244;
        padding: 15px 17px;
        border-radius: 12px;
    }
    [data-testid="stMetricLabel"] {color: #cbd5e1;}
    [data-testid="stMetricValue"] {color: #f8fafc;}
    div[data-testid="stDataFrame"] {border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

REQUIRED = [
    "Product ID", "Product Name", "Category", "Warehouse", "Location",
    "Quantity", "Price", "Supplier", "Status", "Last Restocked"
]

st.title("📦 Inventory Intelligence")
st.caption("Interactive inventory management, business intelligence and decision-support dashboard")

@st.cache_data
def load_csv(file):
    return pd.read_csv(file)

def normalise_columns(frame):
    frame = frame.copy()
    frame.columns = [str(c).strip() for c in frame.columns]
    return frame

def prepare_data(raw):
    df = normalise_columns(raw)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    df["Product ID"] = df["Product ID"].astype("string").str.strip()
    text_cols = ["Product Name", "Category", "Warehouse", "Location", "Supplier", "Status"]
    for col in text_cols:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["Last Restocked"] = pd.to_datetime(df["Last Restocked"], errors="coerce")

    df["Inventory Value"] = df["Quantity"].fillna(0) * df["Price"].fillna(0)
    df["Days Since Restocked"] = (pd.Timestamp(date.today()) - df["Last Restocked"]).dt.days

    return df

def money(value, currency):
    return f"{currency} {value:,.2f}"

def safe_count(series):
    return int(series.nunique(dropna=True))

def make_status(df, low_threshold=None, moderate_threshold=None):
    return (
        df["Status"]
        .astype("string")
        .str.strip()
        .str.title()
    )

def metric_row(df, currency):
    products = safe_count(df["Product ID"])
    quantity = df["Quantity"].sum(min_count=1)
    value = df["Inventory Value"].sum()
    low = safe_count(df.loc[df["Stock Level"] == "Low Stock", "Product ID"])
    out = safe_count(df.loc[df["Stock Level"] == "Out of Stock", "Product ID"])
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Unique products", f"{products:,}")
    c2.metric("Units in stock", f"{0 if pd.isna(quantity) else quantity:,.0f}")
    c3.metric("Inventory value", money(value, currency))
    c4.metric("Low-stock items", f"{low:,}")
    c5.metric("Out-of-stock items", f"{out:,}")

def chart_empty(message="No records available for this selection."):
    st.info(message)

with st.sidebar:
    st.header("Data & settings")
    uploaded = st.file_uploader("Upload inventory CSV", type=["csv"])
    st.caption("Expected columns: Product ID, Product Name, Category, Warehouse, Location, Quantity, Price, Supplier, Status, Last Restocked.")
    currency = st.selectbox("Currency label", ["KSh", "USD", "EUR", "GBP"], index=0)
    low_threshold = st.number_input("Low-stock threshold (units)", min_value=0, value=10, step=1)
    moderate_threshold = st.number_input("Moderate-stock upper limit", min_value=1, value=50, step=1)
    stale_days = st.number_input("Restocking age alert (days)", min_value=1, value=60, step=1)

if moderate_threshold <= low_threshold:
    st.error("Moderate-stock upper limit must be greater than the low-stock threshold.")
    st.stop()

if uploaded is None:
    st.info("Upload your inventory CSV to begin. You can download a sample template below.")
    template = pd.DataFrame(columns=REQUIRED)
    st.download_button(
        "Download CSV template",
        template.to_csv(index=False).encode("utf-8"),
        file_name="cleaned_warehouse_messy_data.csv.csv",
        mime="text/csv",
    )
    st.markdown("""
    **Example data format**

    | Product ID | Product Name | Category | Warehouse | Location | Quantity | Price | Supplier | Status | Last Restocked |
    |---|---|---|---|---|---:|---:|---|---|---|
    | P001 | Rice 2kg | Groceries | Main | Nairobi | 8 | 250 | Supplier A | Active | 2026-11-20 |
    | P002 | Cooking Oil 1L | Groceries | Main | Nairobi | 45 | 320 | Supplier B | Active | 2026-12-01 |
    """)
    st.stop()

try:
    raw = load_csv(uploaded)
    df = prepare_data(raw)
except Exception as exc:
    st.error(f"Could not read this dataset: {exc}")
    st.stop()

if df.empty:
    st.warning("The uploaded file has no data rows.")
    st.stop()

# Apply user-defined stock classifications.
df["Stock Level"] = make_status(df, low_threshold, moderate_threshold)

with st.sidebar:
    st.divider()
    st.subheader("Dashboard filters")
    def filter_options(column):
        vals = sorted(df[column].dropna().astype(str).unique().tolist())
        return st.multiselect(f"Filter by {column}", vals, default=vals)

    selected_categories = filter_options("Category")
    selected_warehouses = filter_options("Warehouse")
    selected_locations = filter_options("Location")
    selected_suppliers = filter_options("Supplier")
    selected_stock = st.multiselect(
        "Filter by stock level",
        ["In Stock", "Low Stock", "Out of Stock"],
        default=["In Stock", "Low Stock", "Out of Stock"],
    )

filtered = df[
    df["Category"].astype(str).isin(selected_categories)
    & df["Warehouse"].astype(str).isin(selected_warehouses)
    & df["Location"].astype(str).isin(selected_locations)
    & df["Supplier"].astype(str).isin(selected_suppliers)
    & df["Stock Level"].isin(selected_stock)
].copy()

st.caption(f"Showing {len(filtered):,} of {len(df):,} rows after filters.")
if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

tabs = st.tabs([
    "📊 Overview", "🏬 Warehouses", "🛒 Products & Categories",
    "🚚 Suppliers", "🔄 Restocking", "💡 Business Insights", "📋 Data Explorer"
])

# OVERVIEW
with tabs[0]:
    st.subheader("Inventory overview")
    metric_row(filtered, currency)
    left, right = st.columns(2)
    with left:
        stock_counts = filtered.groupby("Stock Level", dropna=False)["Product ID"].nunique().reset_index(name="Products")
        if not stock_counts.empty:
            fig = px.pie(stock_counts, names="Stock Level", values="Products", hole=0.58,
                         title="Product distribution by stock level")
            st.plotly_chart(fig, use_container_width=True)
    with right:
        cat_value = filtered.groupby("Category", dropna=False)["Inventory Value"].sum().reset_index()
        cat_value = cat_value.sort_values("Inventory Value", ascending=False).head(12)
        if not cat_value.empty:
            fig = px.bar(cat_value, x="Category", y="Inventory Value", title="Inventory value by category",
                         labels={"Inventory Value": f"Inventory value ({currency})"})
            st.plotly_chart(fig, use_container_width=True)

    top_products = filtered.groupby(["Product ID", "Product Name"], dropna=False).agg(
        Quantity=("Quantity", "sum"), Inventory_Value=("Inventory Value", "sum")
    ).reset_index().sort_values("Inventory_Value", ascending=False).head(10)
    st.plotly_chart(
        px.bar(top_products, x="Inventory_Value", y="Product Name", orientation="h",
               title="Top 10 products by inventory value",
               labels={"Inventory_Value": f"Inventory value ({currency})"}),
        use_container_width=True
    )

# WAREHOUSES
with tabs[1]:
    st.subheader("Warehouse performance")
    wh = filtered.groupby(["Warehouse", "Location"], dropna=False).agg(
        Units=("Quantity", "sum"),
        Inventory_Value=("Inventory Value", "sum"),
        Unique_Products=("Product ID", "nunique")
    ).reset_index()
    a, b = st.columns(2)
    with a:
        st.plotly_chart(px.bar(wh, x="Warehouse", y="Units", color="Location",
                               title="Stock quantity by warehouse"), use_container_width=True)
    with b:
        st.plotly_chart(px.bar(wh, x="Warehouse", y="Inventory_Value", color="Location",
                               title=f"Inventory value by warehouse ({currency})"), use_container_width=True)

    wh_status = filtered.groupby(["Warehouse", "Stock Level"])["Product ID"].nunique().reset_index(name="Products")
    st.plotly_chart(px.bar(wh_status, x="Warehouse", y="Products", color="Stock Level",
                           barmode="stack", title="Stock health by warehouse"), use_container_width=True)
    st.dataframe(wh, use_container_width=True, hide_index=True)

# PRODUCTS & CATEGORIES
with tabs[2]:
    st.subheader("Product and category analysis")
    a, b = st.columns(2)
    with a:
        cat_qty = filtered.groupby("Category", dropna=False)["Quantity"].sum().reset_index()
        st.plotly_chart(px.bar(cat_qty, x="Category", y="Quantity",
                               title="Units in stock by category"), use_container_width=True)
    with b:
        cat_products = filtered.groupby("Category", dropna=False)["Product ID"].nunique().reset_index(name="Products")
        st.plotly_chart(px.treemap(cat_products, path=["Category"], values="Products",
                                   title="Product count by category"), use_container_width=True)

    product_summary = filtered.groupby(["Product ID", "Product Name", "Category"], dropna=False).agg(
        Quantity=("Quantity", "sum"),
        Unit_Price=("Price", "mean"),
        Inventory_Value=("Inventory Value", "sum"),
        Stock_Level=("Stock Level", "first")
    ).reset_index().sort_values("Inventory_Value", ascending=False)
    st.markdown("**Products with the highest inventory value**")
    st.dataframe(product_summary.head(20), use_container_width=True, hide_index=True)

    st.markdown("**Product lookup**")
    query = st.text_input("Search by product name or product ID")
    if query:
        found = filtered[
            filtered["Product Name"].astype(str).str.contains(query, case=False, na=False)
            | filtered["Product ID"].astype(str).str.contains(query, case=False, na=False)
        ]
        st.dataframe(found, use_container_width=True, hide_index=True)

# SUPPLIERS
with tabs[3]:
    st.subheader("Supplier analysis")
    supplier = filtered.groupby("Supplier", dropna=False).agg(
        Products=("Product ID", "nunique"),
        Units=("Quantity", "sum"),
        Inventory_Value=("Inventory Value", "sum")
    ).reset_index().sort_values("Inventory_Value", ascending=False)
    a, b = st.columns(2)
    with a:
        st.plotly_chart(px.bar(supplier, x="Supplier", y="Products",
                               title="Unique products by supplier"), use_container_width=True)
    with b:
        st.plotly_chart(px.bar(supplier, x="Supplier", y="Inventory_Value",
                               title=f"Inventory value by supplier ({currency})"), use_container_width=True)

    supplier_stock = filtered.groupby(["Supplier", "Stock Level"])["Product ID"].nunique().reset_index(name="Products")
    st.plotly_chart(px.bar(supplier_stock, x="Supplier", y="Products", color="Stock Level",
                           barmode="stack", title="Stock status by supplier"), use_container_width=True)
    st.dataframe(supplier, use_container_width=True, hide_index=True)
    st.caption("This describes the inventory associated with each supplier. It does not measure delivery reliability or supplier quality.")

# RESTOCKING
with tabs[4]:
    st.subheader("Restocking and replenishment")
    dated = filtered.dropna(subset=["Last Restocked"]).copy()
    if dated.empty:
        chart_empty("No valid Last Restocked dates were found.")
    else:
        stale = dated[dated["Days Since Restocked"] >= stale_days]
        a, b, c = st.columns(3)
        a.metric("Products with restock date", f"{dated['Product ID'].nunique():,}")
        b.metric(f"Not restocked in {stale_days}+ days", f"{stale['Product ID'].nunique():,}")
        avg_days = dated.groupby("Product ID")["Days Since Restocked"].first().mean()
        c.metric("Average days since restocking", f"{avg_days:.1f}" if pd.notna(avg_days) else "N/A")

        restock_age = dated.groupby("Product ID", as_index=False).agg(
            Product_Name=("Product Name", "first"),
            Supplier=("Supplier", "first"),
            Warehouse=("Warehouse", "first"),
            Quantity=("Quantity", "sum"),
            Days_Since_Restocked=("Days Since Restocked", "first"),
            Stock_Level=("Stock Level", "first")
        ).sort_values("Days_Since_Restocked", ascending=False)
        st.plotly_chart(px.histogram(restock_age, x="Days_Since_Restocked", nbins=20,
                                     title="Distribution of days since last restocking"), use_container_width=True)
        st.markdown("**Oldest restocked products**")
        st.dataframe(restock_age.head(25), use_container_width=True, hide_index=True)
        st.markdown("**Potential replenishment priorities**")
        priorities = restock_age[
            (restock_age["Stock_Level"].isin(["Low Stock", "Out of Stock"]))
            | (restock_age["Days_Since_Restocked"] >= stale_days)
        ]
        st.dataframe(priorities, use_container_width=True, hide_index=True)
    st.caption("An old restock date alone does not prove that an item needs replenishment. Check demand, reorder points and supplier lead times.")

# BUSINESS INSIGHTS
with tabs[5]:
    st.subheader("Business insights and action list")
    low_items = filtered[filtered["Stock Level"] == "Low Stock"]
    out_items = filtered[filtered["Stock Level"] == "Out of Stock"]
    high_value = filtered.groupby(["Product ID", "Product Name"], dropna=False)["Inventory Value"].sum().nlargest(5)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Replenishment attention")
        st.write(f"- **{low_items['Product ID'].nunique()}** unique products are in the low-stock range.")
        st.write(f"- **{out_items['Product ID'].nunique()}** unique products are out of stock.")
        if len(low_items) or len(out_items):
            st.warning("Review these products against sales demand and reorder levels before placing purchase orders.")
        else:
            st.success("No low-stock or out-of-stock products appear under the selected thresholds.")
    with col2:
        st.markdown("#### Inventory concentration")
        if not high_value.empty:
            st.write("The highest-value inventory items in the current selection are:")
            st.dataframe(high_value.rename("Inventory Value").reset_index(), use_container_width=True, hide_index=True)
        st.write("Review high-value products regularly because they may tie up a larger share of working capital.")

    st.markdown("#### Suggested management actions")
    actions = []
    if len(out_items):
        actions.append("Investigate out-of-stock items and check whether customer demand is being missed.")
    if len(low_items):
        actions.append("Review low-stock products against product-specific reorder points.")
    if "Days Since Restocked" in filtered and filtered["Days Since Restocked"].ge(stale_days).any():
        actions.append("Review older restock dates alongside current stock and sales movement.")
    if filtered["Warehouse"].nunique() > 1:
        actions.append("Compare warehouse stock balances before purchasing more stock; transfers may be possible.")
    if not actions:
        actions.append("Continue monitoring stock levels and validate reorder settings against actual demand.")
    for item in actions:
        st.markdown(f"- {item}")

    st.info("These are rule-based observations from the available snapshot, not predictions. Add sales history, purchase costs and reorder settings for stronger decision support.")

# DATA EXPLORER
with tabs[6]:
    st.subheader("Filtered inventory data")
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv_bytes,
                       file_name="filtered_inventory_data.csv", mime="text/csv")
    st.markdown("#### Data quality checks")
    quality = pd.DataFrame({
        "Column": df.columns,
        "Missing values": [int(df[c].isna().sum()) for c in df.columns],
        "Missing %": [round(df[c].isna().mean() * 100, 2) for c in df.columns],
        "Data type": [str(df[c].dtype) for c in df.columns]
    })
    st.dataframe(quality, use_container_width=True, hide_index=True)
    duplicate_ids = int(df["Product ID"].duplicated(keep=False).sum())
    st.write(f"Rows with a Product ID that appears more than once: **{duplicate_ids:,}**")
    st.caption("Repeated Product IDs may be valid if a product is recorded separately by warehouse or supplier. Confirm the intended grain of the dataset before removing duplicates.")

st.divider()
st.caption("Inventory Intelligence • Built with Streamlit, Pandas and Plotly")

# ABOUT ME & AUTHOR
st.divider()

about_tab, author_tab = st.tabs(["👨‍💻 About Me", "✍️ Author"])

with about_tab:
    st.subheader("About Inventory Intelligence")

    st.markdown("""
    **Inventory Intelligence** is an interactive inventory management
    and business intelligence dashboard designed to help businesses
    monitor stock levels, evaluate inventory value, and make
    data-informed operational decisions.

    The application provides insights into product availability,
    warehouse performance, supplier inventory, and restocking
    requirements through interactive visualisations and data analysis.

    **Key capabilities:**
    - Inventory monitoring and stock-level classification.
    - Inventory valuation and product performance analysis.
    - Warehouse and supplier performance insights.
    - Restocking analysis and replenishment priorities.
    - Business intelligence metrics and actionable insights.
    - Data quality checks and filtered data exports.

    **Technology stack:** Python, Streamlit, Pandas, Plotly and CSV.
    """)

with author_tab:
    st.subheader("About the Author")

    st.markdown("""
    ### James Mungai Muhia

    **Data Science & Analytics Graduate | Data Analyst | Developer**

    I am a Data Science and Analytics graduate passionate about
    transforming raw data into meaningful insights that support
    better business decisions.

    My interests include data analytics, business intelligence,
    machine learning, and building practical data-driven applications.

    I enjoy working with real-world datasets, developing interactive
    dashboards, and using technology to solve business problems.

    **Technical Skills**
    - Programming: Python, SQL
    - Data Analysis: Pandas, Excel
    - Visualisation: Power BI, Plotly
    - Application Development: Streamlit, Django

    **Connect with me:**

    - [GitHub](https://github.com/jamesmungai254)
    - [Medium](https://medium.com/@mungaijames6303)
    """)

    st.caption("Built with a passion for data, technology and continuous learning.")
