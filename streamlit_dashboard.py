import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Delivery Analytics Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# DARK THEME STYLING
# =========================
st.markdown("""
<style>
    .stApp { background-color: #0e1117; }
    .main .block-container { padding: 2rem 3rem; background-color: #0e1117; }
    [data-testid="stSidebar"] { background-color: #1a1d24; border-right: 1px solid #262b35; }
    [data-testid="stSidebar"] * { color: #ffffff !important; }
    h1 { color: #ffffff; font-weight: 700; font-size: 2.5rem !important; margin-bottom: 0.5rem; }
    h2 { color: #ffffff; font-weight: 600; font-size: 1.8rem !important; margin-top: 2rem; margin-bottom: 1rem; }
    h3 { color: #ffffff; font-weight: 600; font-size: 1.3rem !important; }
    div[data-testid="metric-container"] { background-color: #1a1d24; border: 1px solid #262b35; border-radius: 12px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.3); }
    [data-testid="stMetricLabel"] { color: #9ca3af !important; font-size: 0.9rem; font-weight: 500; }
    [data-testid="stMetricValue"] { color: #ffffff !important; font-size: 2rem; font-weight: 700; }
    [data-testid="stMetricDelta"] { font-size: 0.85rem; font-weight: 600; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: transparent; border-bottom: 1px solid #262b35; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: transparent; color: #9ca3af; border: none; border-bottom: 2px solid transparent; font-weight: 600; padding: 0 24px; }
    .stTabs [data-baseweb="tab"]:hover { background-color: #1a1d24; color: #ffffff; }
    .stTabs [aria-selected="true"] { background-color: transparent !important; color: #ffffff !important; border-bottom: 2px solid #3b82f6 !important; }
    .stButton > button { background-color: #3b82f6; color: white; border: none; border-radius: 8px; padding: 0.5rem 1.5rem; font-weight: 600; transition: all 0.2s; }
    .stButton > button:hover { background-color: #2563eb; box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4); }
    .stDownloadButton > button { background-color: #10b981; border: none; border-radius: 8px; padding: 0.5rem 1.5rem; font-weight: 600; }
    .stDownloadButton > button:hover { background-color: #059669; }
    .stTextInput > div > div > input, .stSelectbox > div > div > div, .stMultiSelect > div > div > div { background-color: #1a1d24; color: #ffffff; border: 1px solid #262b35; border-radius: 8px; }
    [data-testid="stFileUploader"] { background-color: #1a1d24; border: 1px solid #262b35; border-radius: 8px; padding: 1rem; }
    .stDataFrame { background-color: #1a1d24; border: 1px solid #262b35; border-radius: 8px; }
    .stAlert { background-color: #1a1d24; border: 1px solid #262b35; border-radius: 8px; color: #ffffff; }
    .stSlider > div > div > div { background-color: #3b82f6; }
    p, span, div { color: #d1d5db; }
    .js-plotly-plot { background-color: #1a1d24 !important; border-radius: 12px; border: 1px solid #262b35; }
</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================
st.title("📦 Delivery Analytics Dashboard")
st.markdown("---")

# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    st.markdown("---")
    
    company_name = st.text_input("Company Name", "FastTrack Logistics")
    
    st.markdown("---")
    st.markdown("## 📁 Data Source")
    
    data_mode = st.radio(
        "Choose mode:",
        ["Upload Files", "Generate Sample"],
        label_visibility="collapsed"
    )
    
    df_list = []
    
    if data_mode == "Upload Files":
        st.info("Upload multiple files (CSV, Excel, JSON)")
        
        uploaded_csvs = st.file_uploader("CSV files", type=["csv"], accept_multiple_files=True)
        uploaded_excels = st.file_uploader("Excel files", type=["xlsx", "xls"], accept_multiple_files=True)
        uploaded_jsons = st.file_uploader("JSON files", type=["json"], accept_multiple_files=True)
        
        for file in uploaded_csvs:
            try:
                df_temp = pd.read_csv(file)
                df_list.append(df_temp)
                st.success(f"✓ {file.name}: {len(df_temp):,} rows")
            except Exception as e:
                st.error(f"✗ {file.name}: {str(e)}")
        
        for file in uploaded_excels:
            try:
                df_temp = pd.read_excel(file)
                df_list.append(df_temp)
                st.success(f"✓ {file.name}: {len(df_temp):,} rows")
            except Exception as e:
                st.error(f"✗ {file.name}: {str(e)}")
        
        for file in uploaded_jsons:
            try:
                df_temp = pd.read_json(file)
                df_list.append(df_temp)
                st.success(f"✓ {file.name}: {len(df_temp):,} rows")
            except Exception as e:
                st.error(f"✗ {file.name}: {str(e)}")
        
        if df_list:
            df = pd.concat(df_list, ignore_index=True)
            st.markdown(f"**Total: {len(df):,} records**")
        else:
            df = None
    
    else:
        np.random.seed(42)
        n_records = 1000
        start_date = datetime.now() - timedelta(days=180)
        
        dates = [start_date + timedelta(days=np.random.randint(0, 180)) for _ in range(n_records)]
        
        df = pd.DataFrame({
            "order_id": [f"ORD{str(i).zfill(5)}" for i in range(1, n_records + 1)],
            "order_date": dates,
            "delivery_status": np.random.choice(
                ["Delivered", "Undelivered", "In Transit", "Pending", "Returned"],
                n_records,
                p=[0.72, 0.10, 0.08, 0.06, 0.04]
            ),
            "product_category": np.random.choice(
                ["Electronics", "Clothing", "Books", "Food", "Home & Garden", "Sports"],
                n_records
            ),
            "region": np.random.choice(
                ["North", "South", "East", "West", "Central"],
                n_records
            ),
            "sales_amount": np.random.randint(50, 500, n_records),
            "cost_dzd": np.random.randint(30, 300, n_records),
            "delivery_time_hours": np.random.randint(2, 120, n_records),
            "distance_km": np.round(np.random.uniform(5, 250, n_records), 1),
            "package_weight_kg": np.round(np.random.uniform(0.5, 25, n_records), 2),
            "customer_rating": np.random.choice([1, 2, 3, 4, 5], n_records, p=[0.03, 0.07, 0.15, 0.35, 0.40])
        })
        
        st.success(f"✓ Generated {n_records} records")
    
    st.markdown("---")
    st.markdown("## 🕒 Time Filter")
    time_filter = st.selectbox("Period:", ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days", "Last 180 Days"])

# =========================
# CHECK DATA
# =========================
if df is None or df.empty:
    st.info("👈 Upload data or generate sample to begin")
    st.stop()

# Store original df for reference
df_original = df.copy()

# =========================
# DATA PREPROCESSING
# =========================
df.columns = df.columns.str.strip().str.replace(" ", "_").str.lower()

date_col = None
for col in df.columns:
    if any(word in col for word in ["date", "time", "day"]):
        try:
            df[col] = pd.to_datetime(df[col], errors='coerce')
            date_col = col
            break
        except:
            pass

status_col = None
for col in df.columns:
    if any(word in col for word in ["status", "delivery", "state"]):
        status_col = col
        break

if status_col:
    df["_status_clean"] = df[status_col].astype(str).str.lower().str.strip()

# Apply time filter and calculate changes
df_current = df.copy()
df_previous = df.copy()

if date_col and time_filter != "All Time":
    max_date = df[date_col].max()
    days = int(time_filter.split()[1])
    
    # Current period
    df_current = df[df[date_col] >= max_date - timedelta(days=days)]
    
    # Previous period (for comparison)
    df_previous = df[(df[date_col] >= max_date - timedelta(days=days*2)) & 
                     (df[date_col] < max_date - timedelta(days=days))]

# Use current period for display
df = df_current

num_cols = df.select_dtypes("number").columns.tolist()
cat_cols = df.select_dtypes(["object", "category"]).columns.tolist()

# =========================
# CALCULATE ACCURATE METRICS
# =========================
total_current = len(df_current)
total_previous = len(df_previous) if len(df_previous) > 0 else total_current

if status_col:
    delivered_current = (df_current["_status_clean"] == "delivered").sum()
    delivered_previous = (df_previous["_status_clean"] == "delivered").sum() if len(df_previous) > 0 else delivered_current
    
    undelivered_current = df_current["_status_clean"].isin(["undelivered", "returned", "failed"]).sum()
    undelivered_previous = df_previous["_status_clean"].isin(["undelivered", "returned", "failed"]).sum() if len(df_previous) > 0 else undelivered_current
    
    in_transit_current = df_current["_status_clean"].isin(["in transit", "pending"]).sum()
    in_transit_previous = df_previous["_status_clean"].isin(["in transit", "pending"]).sum() if len(df_previous) > 0 else in_transit_current
    
    delivery_rate_current = (delivered_current / total_current * 100) if total_current > 0 else 0
    delivery_rate_previous = (delivered_previous / total_previous * 100) if total_previous > 0 else 0
    
    # Calculate deltas
    delivered_delta = delivered_current - delivered_previous
    delivered_delta_pct = ((delivered_current - delivered_previous) / delivered_previous * 100) if delivered_previous > 0 else 0
    
    undelivered_delta = undelivered_current - undelivered_previous
    undelivered_delta_pct = ((undelivered_current - undelivered_previous) / undelivered_previous * 100) if undelivered_previous > 0 else 0
    
    in_transit_delta = in_transit_current - in_transit_previous
    in_transit_delta_pct = ((in_transit_current - in_transit_previous) / in_transit_previous * 100) if in_transit_previous > 0 else 0
    
    rate_delta = delivery_rate_current - delivery_rate_previous

# =========================
# MAIN METRICS
# =========================
st.markdown(f"## All-Time Statistics")
st.markdown("")

col1, col2, col3, col4 = st.columns(4)

if status_col:
    with col1:
        st.metric(
            "Total Orders",
            f"{total_current:,}",
            f"{'+' if total_current >= total_previous else ''}{total_current - total_previous} ({((total_current - total_previous) / total_previous * 100) if total_previous > 0 else 0:.2f}%)"
        )
    
    with col2:
        st.metric(
            "Delivered",
            f"{delivered_current:,}",
            f"{'+' if delivered_delta >= 0 else ''}{delivered_delta} ({'+' if delivered_delta_pct >= 0 else ''}{delivered_delta_pct:.2f}%)"
        )
    
    with col3:
        st.metric(
            "Undelivered",
            f"{undelivered_current:,}",
            f"{'+' if undelivered_delta >= 0 else ''}{undelivered_delta} ({'+' if undelivered_delta_pct >= 0 else ''}{undelivered_delta_pct:.2f}%)",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            "Success Rate",
            f"{delivery_rate_current:.1f}%",
            f"{'+' if rate_delta >= 0 else ''}{rate_delta:.2f}%"
        )
else:
    with col1:
        st.metric("Total Records", f"{total_current:,}")
    with col2:
        st.metric("Columns", len(df.columns))
    with col3:
        st.metric("Numeric Fields", len(num_cols))
    with col4:
        st.metric("Data Quality", f"{((1 - df.isna().sum().sum() / (len(df) * len(df.columns))) * 100):.1f}%")

st.markdown("---")

# =========================
# TABS
# =========================
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Analytics", "🗺️ Regional", "📋 Data"])

# Dark theme for plotly charts
chart_layout = {
    'plot_bgcolor': '#1a1d24',
    'paper_bgcolor': '#1a1d24',
    'font': {'color': '#ffffff', 'size': 12},
    'xaxis': {'gridcolor': '#262b35', 'linecolor': '#262b35', 'zerolinecolor': '#262b35'},
    'yaxis': {'gridcolor': '#262b35', 'linecolor': '#262b35', 'zerolinecolor': '#262b35'},
    'margin': {'l': 50, 'r': 20, 't': 40, 'b': 50}
}

# =========================
# TAB 1 — OVERVIEW
# =========================
with tab1:
    if status_col:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Delivery Status")
            status_counts = df[status_col].value_counts()
            
            fig = go.Figure(data=[go.Pie(
                labels=status_counts.index,
                values=status_counts.values,
                hole=0.5,
                marker=dict(colors=['#3b82f6', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6']),
                textfont=dict(size=14, color='#ffffff'),
                textposition='inside',
                textinfo='label+percent'
            )])
            fig.update_layout(**chart_layout, height=380, showlegend=True, 
                            legend=dict(font=dict(size=11)))
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### Status Comparison")
            fig = go.Figure(data=[go.Bar(
                x=status_counts.index,
                y=status_counts.values,
                marker=dict(color=['#3b82f6', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6']),
                text=status_counts.values,
                textposition='outside',
                textfont=dict(size=12, color='#ffffff')
            )])
            fig.update_layout(**chart_layout, height=380, showlegend=False)
            fig.update_xaxis(title="Status", tickfont=dict(size=11))
            fig.update_yaxis(title="Count", tickfont=dict(size=11))
            st.plotly_chart(fig, use_container_width=True)
    
    if date_col:
        st.markdown("### Orders Timeline")
        df_timeline = df.copy()
        df_timeline['date'] = pd.to_datetime(df_timeline[date_col]).dt.date
        timeline_data = df_timeline.groupby('date').size().reset_index(name='orders')
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=timeline_data['date'],
            y=timeline_data['orders'],
            fill='tozeroy',
            fillcolor='rgba(59, 130, 246, 0.3)',
            line=dict(color='#3b82f6', width=2),
            mode='lines'
        ))
        fig.update_layout(**chart_layout, height=320)
        fig.update_xaxis(title="Date", tickfont=dict(size=11))
        fig.update_yaxis(title="Orders", tickfont=dict(size=11))
        st.plotly_chart(fig, use_container_width=True)
    
    # Data summary
    st.markdown("### Data Summary")
    if num_cols:
        summary_df = df[num_cols].describe().T
        summary_df = summary_df.round(2)
        st.dataframe(summary_df, use_container_width=True, height=300)

# =========================
# TAB 2 — ANALYTICS
# =========================
with tab2:
    st.markdown("### Chart Builder")
    
    if num_cols:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            chart_type = st.selectbox("Chart Type", ["Line", "Bar", "Scatter", "Box", "Histogram"])
        
        with col2:
            y_col = st.selectbox("Metric", num_cols)
        
        with col3:
            color_col = st.selectbox("Color By", [None] + cat_cols)
        
        st.markdown(f"#### {chart_type} Chart: {y_col}")
        
        colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16']
        
        if chart_type == "Line":
            if color_col:
                fig = px.line(df, y=y_col, color=color_col, color_discrete_sequence=colors)
            else:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    y=df[y_col],
                    x=df.index,
                    mode='lines',
                    line=dict(color='#3b82f6', width=2),
                    name=y_col
                ))
        elif chart_type == "Bar":
            if cat_cols and color_col:
                grouped = df.groupby(color_col)[y_col].mean().reset_index()
                fig = px.bar(grouped, x=color_col, y=y_col, color=color_col, 
                           color_discrete_sequence=colors, text=y_col)
                fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
            else:
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=df.index[:50],
                    y=df[y_col].iloc[:50],
                    marker=dict(color='#3b82f6')
                ))
        elif chart_type == "Scatter":
            if len(num_cols) >= 2:
                x_col = st.selectbox("X-axis", [c for c in num_cols if c != y_col])
                fig = px.scatter(df, x=x_col, y=y_col, color=color_col, 
                               color_discrete_sequence=colors)
            else:
                fig = px.scatter(df, y=y_col, color=color_col, 
                               color_discrete_sequence=colors)
        elif chart_type == "Box":
            if color_col:
                fig = px.box(df, y=y_col, x=color_col, color=color_col, 
                           color_discrete_sequence=colors)
            else:
                fig = go.Figure()
                fig.add_trace(go.Box(y=df[y_col], marker=dict(color='#3b82f6'), name=y_col))
        else:  # Histogram
            if color_col:
                fig = px.histogram(df, x=y_col, color=color_col, 
                                 color_discrete_sequence=colors, barmode='overlay')
            else:
                fig = go.Figure()
                fig.add_trace(go.Histogram(x=df[y_col], marker=dict(color='#3b82f6')))
        
        fig.update_layout(**chart_layout, height=450)
        st.plotly_chart(fig, use_container_width=True)
        
        # Correlation heatmap
        if len(num_cols) >= 2:
            st.markdown("### Correlation Matrix")
            corr = df[num_cols].corr()
            
            fig = go.Figure(data=go.Heatmap(
                z=corr.values,
                x=corr.columns,
                y=corr.columns,
                colorscale='RdBu_r',
                zmid=0,
                zmin=-1,
                zmax=1,
                text=corr.values.round(2),
                texttemplate='%{text}',
                textfont={"size": 10},
                colorbar=dict(title="Correlation")
            ))
            fig.update_layout(**chart_layout, height=500)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("⚠️ No numeric columns available for visualization")

# =========================
# TAB 3 — REGIONAL
# =========================
with tab3:
    st.markdown("### Regional Performance")
    
    region_col = None
    for col in cat_cols:
        if "region" in col or "location" in col or "area" in col:
            region_col = col
            break
    
    if region_col:
        region_stats = df.groupby(region_col).agg({
            df.columns[0]: 'count'
        }).rename(columns={df.columns[0]: 'total_orders'})
        
        if status_col:
            delivered_by_region = df[df["_status_clean"] == "delivered"].groupby(region_col).size()
            region_stats['delivered'] = delivered_by_region.fillna(0).astype(int)
            region_stats['success_rate'] = (region_stats['delivered'] / region_stats['total_orders'] * 100).round(1)
        
        st.dataframe(region_stats, use_container_width=True, height=200)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Orders by Region")
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=region_stats.index,
                y=region_stats['total_orders'],
                marker=dict(color='#3b82f6'),
                text=region_stats['total_orders'],
                textposition='outside',
                textfont=dict(size=12, color='#ffffff')
            ))
            fig.update_layout(**chart_layout, height=350)
            fig.update_xaxis(title="Region", tickfont=dict(size=11))
            fig.update_yaxis(title="Total Orders", tickfont=dict(size=11))
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'success_rate' in region_stats.columns:
                st.markdown("#### Success Rate by Region")
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=region_stats.index,
                    y=region_stats['success_rate'],
                    marker=dict(
                        color=region_stats['success_rate'],
                        colorscale=[[0, '#ef4444'], [0.5, '#f59e0b'], [1, '#10b981']],
                        cmin=0,
                        cmax=100
                    ),
                    text=region_stats['success_rate'].apply(lambda x: f"{x:.1f}%"),
                    textposition='outside',
                    textfont=dict(size=12, color='#ffffff')
                ))
                fig.update_layout(**chart_layout, height=350)
                fig.update_xaxis(title="Region", tickfont=dict(size=11))
                fig.update_yaxis(title="Success Rate (%)", tickfont=dict(size=11))
                st.plotly_chart(fig, use_container_width=True)
        
        # Status breakdown by region
        if status_col:
            st.markdown("### Status Distribution by Region")
            status_region = pd.crosstab(df[region_col], df[status_col])
            
            fig = go.Figure()
            colors_status = ['#3b82f6', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6']
            
            for i, status in enumerate(status_region.columns):
                fig.add_trace(go.Bar(
                    name=status,
                    x=status_region.index,
                    y=status_region[status],
                    marker=dict(color=colors_status[i % len(colors_status)])
                ))
            
            fig.update_layout(**chart_layout, barmode='group', height=400, 
                            legend=dict(font=dict(size=11)))
            fig.update_xaxis(title="Region", tickfont=dict(size=11))
            fig.update_yaxis(title="Count", tickfont=dict(size=11))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("ℹ️ No region column detected in the data")

# =========================
# TAB 4 — DATA
# =========================
with tab4:
    st.markdown("### Data Explorer")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search = st.text_input("Search", placeholder="Search across all columns...")
    
    with col2:
        rows = st.slider("Rows to display", 10, min(500, len(df)), 100)
    
    filtered_df = df.copy()
    
    if search:
        mask = df.astype(str).apply(
            lambda col: col.str.contains(search, case=False, na=False)
        ).any(axis=1)
        filtered_df = df[mask]
    
    st.markdown(f"**Showing {min(rows, len(filtered_df)):,} of {len(filtered_df):,} records**")
    st.dataframe(filtered_df.head(rows), use_container_width=True, height=400)
    
    st.markdown("### Export Data")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "Download CSV",
            csv,
            f"delivery_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "text/csv"
        )
    
    with col2:
        json_str = filtered_df.to_json(orient='records', indent=2)
        st.download_button(
            "Download JSON",
            json_str,
            f"delivery_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            "application/json"
        )
    
    with col3:
        if st.button("View Statistics"):
            st.dataframe(filtered_df.describe(), use_container_width=True)

# =========================
# FOOTER
# =========================
st.markdown("---")
st.markdown(f"<p style='text-align: center; color: #6b7280;'>{company_name} • Dashboard • {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>", unsafe_allow_html=True)