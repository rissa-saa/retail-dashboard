import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="Retail BI & Customer Segmentation",
    page_icon="📊",
    layout="wide"
)

# ==================================================
# KPI CARD STYLE (BOX + SHADOW)
# ==================================================
st.markdown("""
<style>
.kpi-card {
    background-color: #ffffff;
    padding: 22px;
    border-radius: 14px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.12);
    text-align: center;
}
.kpi-title {
    font-size: 14px;
    color: #6c757d;
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 34px;
    font-weight: 700;
    color: #212529;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# CLUSTER LABEL
# ==================================================
cluster_labels = {
    0: "Hibernating",
    1: "Loyal",
    2: "VIP",
    3: "Churn Risk"
}

# ==================================================
# LOAD DATA
# ==================================================
@st.cache_data
def load_sales_data():
    base_dir = Path(__file__).parent
    df = pd.read_csv(base_dir / "data" / "retail_sales_dataset.csv")

    df.columns = (
        df.columns.str.strip().str.lower().str.replace(" ", "_")
    )

    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.to_period("M").astype(str)
    return df


@st.cache_data
def load_rfm_data():
    base_dir = Path(__file__).parent
    rfm = pd.read_csv(base_dir / "data" / "hasil_segmentasi_pelanggan.csv")
    rfm.columns = rfm.columns.str.strip().str.lower()
    return rfm


df = load_sales_data()
rfm_df = load_rfm_data()

# ==================================================
# SIDEBAR FILTER
# ==================================================
st.sidebar.title("🔎 Filter Dashboard")

date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    value=(df['date'].min(), df['date'].max())
)

category = st.sidebar.multiselect(
    "Kategori Produk",
    options=df['product_category'].unique(),
    default=df['product_category'].unique()
)

# ==================================================
# SAFE DATE HANDLING
# ==================================================
if isinstance(date_range, tuple):
    start_date, end_date = date_range if len(date_range) == 2 else (date_range[0], date_range[0])
else:
    start_date = end_date = date_range

if start_date > end_date:
    start_date, end_date = end_date, start_date

# ==================================================
# FILTER DATA
# ==================================================
filtered_df = df[
    (df['date'] >= pd.to_datetime(start_date)) &
    (df['date'] <= pd.to_datetime(end_date)) &
    (df['product_category'].isin(category))
]

# ==================================================
# HEADER
# ==================================================
st.title("📊 Dashboard BI Retail Sales")
st.caption("Sales Performance & Customer Segmentation (RFM)")

if filtered_df.empty:
    st.warning("⚠️ Tidak ada data sesuai filter.")
    st.stop()

# ==================================================
# KPI BOX (WITH SHADOW)
# ==================================================
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">👥 Total Customers</div>
        <div class="kpi-value">{filtered_df['customer_id'].nunique():,}</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">💰 Total Sales</div>
        <div class="kpi-value">{filtered_df['total_amount'].sum():,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">📦 Quantity Sold</div>
        <div class="kpi-value">{filtered_df['quantity'].sum():,}</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">🧾 Avg Order Value</div>
        <div class="kpi-value">{filtered_df['total_amount'].mean():,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ==================================================
# SALES CHARTS
# ==================================================
c1, c2 = st.columns(2)

with c1:
    st.subheader("📈 Monthly Sales Trend")
    monthly_sales = filtered_df.groupby('month')['total_amount'].sum()
    fig, ax = plt.subplots()
    monthly_sales.plot(marker="o", ax=ax)
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales")
    st.pyplot(fig)

with c2:
    st.subheader("🏆 Top Product Categories")
    top_cat = (
        filtered_df.groupby('product_category')['total_amount']
        .sum().sort_values(ascending=False).head(5)
    )
    fig2, ax2 = plt.subplots()
    top_cat.plot(kind="barh", ax=ax2)
    ax2.invert_yaxis()
    st.pyplot(fig2)
# ==================================================
# CUSTOMER CHARTS (GENDER & AGE)
# ==================================================
st.divider()
c3, c4 = st.columns(2)

with c3:
    st.subheader("🚻 Sales by Gender")

    gender_sales = (
        filtered_df
        .groupby('gender')['total_amount']
        .sum()
    )

    fig3, ax3 = plt.subplots()
    gender_sales.plot(
        kind="pie",
        autopct="%1.1f%%",
        startangle=90,
        ax=ax3
    )
    ax3.set_ylabel("")
    st.pyplot(fig3)

with c4:
    st.subheader("👥 Age Distribution")

    fig4, ax4 = plt.subplots()
    filtered_df['age'].plot(
        kind="hist",
        bins=10,
        ax=ax4
    )
    ax4.set_xlabel("Age")
    ax4.set_ylabel("Number of Customers")
    st.pyplot(fig4)

# ==================================================
# CUSTOMER SEGMENTATION
# ==================================================
st.sidebar.divider()
st.sidebar.subheader("🧩 Customer Segmentation")

enable_segment = st.sidebar.toggle("Aktifkan Segmentasi RFM")

if enable_segment:
    merged_df = filtered_df.merge(
        rfm_df,
        left_on="customer_id",
        right_on="customerid",
        how="left"
    )

    merged_df['cluster_label'] = merged_df['cluster'].map(cluster_labels)

    selected_cluster = st.sidebar.slider(
        "Pilih Cluster",
        int(rfm_df['cluster'].min()),
        int(rfm_df['cluster'].max()),
        int(rfm_df['cluster'].min())
    )

    segment_df = merged_df[merged_df['cluster'] == selected_cluster]
    segment_name = cluster_labels[selected_cluster]

    st.divider()
    st.subheader(f"🤖 Segment: {segment_name} (Cluster {selected_cluster})")

    if not segment_df.empty:
        s1, s2, s3, s4 = st.columns(4)

        s1.metric("🏷️ Segment", segment_name)
        s2.metric("👥 Jumlah Pelanggan", segment_df['customer_id'].nunique())
        s3.metric("💰 Avg Monetary", f"{segment_df['monetary'].mean():,.0f}")
        s4.metric("🔁 Avg Frequency", f"{segment_df['frequency'].mean():.1f}")

        st.subheader("📌 Visualisasi Segmentasi RFM")
        fig5, ax5 = plt.subplots()
        scatter = ax5.scatter(
            merged_df['recency'],
            merged_df['monetary'],
            c=merged_df['cluster'],
            cmap="viridis",
            alpha=0.7
        )
        ax5.set_xlabel("Recency")
        ax5.set_ylabel("Monetary")
        plt.colorbar(scatter, ax=ax5, label="Cluster")
        st.pyplot(fig5)

        st.subheader("🧠 Interpretasi Segmentasi")
        st.markdown("""
- **VIP**: Pelanggan aktif dengan nilai belanja tinggi  
- **Loyal**: Aktif tetapi nilai belanja rendah  
- **Churn Risk**: Pernah bernilai tinggi, lama tidak kembali  
- **Hibernating**: Tidak aktif dan nilai rendah  
        """)

        with st.expander("📄 Detail Customer"):
            st.dataframe(
                segment_df[
                    ['customer_id','cluster_label','recency','frequency','monetary']
                ].drop_duplicates()
            )
