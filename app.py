"""LuLu Mall Sales Dashboard – interactive version of the Colab EDA project."""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "lulu_mall_sales_original.csv"
ACCENT = ["#6C5CE7", "#00CEC9", "#FD79A8", "#FDCB6E", "#74B9FF", "#55EFC4", "#FF7675", "#A29BFE"]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

st.set_page_config(page_title="LuLu Mall Sales Dashboard", page_icon="🛍️", layout="wide")

st.markdown(
    """
<style>
.block-container {padding-top: 2rem;}
.hero {background: linear-gradient(120deg,#6C5CE7 0%,#00CEC9 100%);
       padding: 28px 32px; border-radius: 18px; margin-bottom: 18px;}
.hero h1 {margin: 0; color: white; font-size: 2.1rem;}
.hero p {margin: 6px 0 0; color: rgba(255,255,255,.9); font-size: 1.02rem;}
.kpi {background:#181C30; border:1px solid #262B47; border-radius:16px; padding:16px 18px;}
.kpi .l {color:#9AA0C3; font-size:.8rem; text-transform:uppercase; letter-spacing:.06em;}
.kpi .v {color:#fff; font-size:1.7rem; font-weight:700; margin-top:4px;}
.insight {background:#181C30; border-left:4px solid #00CEC9; border-radius:10px;
          padding:12px 16px; margin-bottom:10px;}
footer {visibility:hidden;}
</style>
""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------ data
@st.cache_data(show_spinner="Loading and cleaning data…")
def load_data(path: Path) -> pd.DataFrame:
    """Same cleaning steps as the notebook."""
    df = pd.read_csv(path)
    df = df.drop_duplicates().reset_index(drop=True)
    df = df.drop(columns=[c for c in ["transaction_id", "customer_id"] if c in df.columns])

    # inconsistent labels
    df["store_category"] = df["store_category"].str.strip().str.title()
    df["gender"] = (
        df["gender"].str.strip().str.lower()
        .map({"m": "Male", "male": "Male", "f": "Female", "female": "Female", "other": "Other"})
    )

    # impossible values -> missing, then fill
    df.loc[(df["age"] < 10) | (df["age"] > 100), "age"] = np.nan
    df.loc[df["total_amount"] <= 0, "total_amount"] = np.nan
    df = df.dropna(subset=["total_amount"]).reset_index(drop=True)

    for col in ["age", "visit_duration_min"]:
        df[col] = df[col].fillna(df.groupby("store_category")[col].transform("median"))
    df["payment_method"] = df["payment_method"].fillna(df["payment_method"].mode()[0])
    df["customer_rating"] = df["customer_rating"].fillna(df["customer_rating"].median())

    # new features
    df["visit_date"] = pd.to_datetime(df["visit_date"])
    df["month"] = df["visit_date"].dt.to_period("M").dt.to_timestamp()
    df["weekday"] = df["visit_date"].dt.day_name()
    df["is_weekend"] = (df["visit_date"].dt.dayofweek >= 5).astype(int)
    df["age_group"] = pd.cut(df["age"], [0, 19, 29, 39, 49, 100],
                             labels=["<20", "20-29", "30-39", "40-49", "50+"])
    df["festival"] = (
        df["is_festival_season"].astype(str).str.strip().str.lower()
        .isin(["1", "true", "yes", "y", "festival"])
        .map({True: "Festival season", False: "Normal days"})
    )
    threshold = df["total_amount"].quantile(0.75)
    df["spender_type"] = np.where(df["total_amount"] >= threshold, "High Spender", "Normal")
    return df


def style(fig, height=380):
    fig.update_layout(
        height=height, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=50, b=10),
        colorway=ACCENT, legend_title_text="",
    )
    return fig


def kpi(col, label, value):
    col.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{value}</div></div>',
                 unsafe_allow_html=True)


if not DATA_PATH.exists():
    st.error(f"Dataset not found. Put your CSV at `{DATA_PATH.relative_to(DATA_PATH.parent.parent)}`.")
    st.stop()

df_all = load_data(DATA_PATH)

# ------------------------------------------------------------------ sidebar
st.sidebar.title("🔎 Filters")
d_min, d_max = df_all["visit_date"].min().date(), df_all["visit_date"].max().date()
date_range = st.sidebar.date_input("Date range", (d_min, d_max), min_value=d_min, max_value=d_max)
branches = st.sidebar.multiselect("Mall branch", sorted(df_all["mall_branch"].dropna().unique()),
                                  default=sorted(df_all["mall_branch"].dropna().unique()))
cats = st.sidebar.multiselect("Store category", sorted(df_all["store_category"].dropna().unique()),
                              default=sorted(df_all["store_category"].dropna().unique()))
incomes = st.sidebar.multiselect("Income band", sorted(df_all["income_band"].dropna().unique()),
                                 default=sorted(df_all["income_band"].dropna().unique()))
st.sidebar.caption("Charts and KPIs update with your selection.")

df = df_all[df_all["mall_branch"].isin(branches) & df_all["store_category"].isin(cats)
            & df_all["income_band"].isin(incomes)]
if len(date_range) == 2:
    df = df[(df["visit_date"].dt.date >= date_range[0]) & (df["visit_date"].dt.date <= date_range[1])]

# ------------------------------------------------------------------ header
st.markdown(
    """<div class="hero"><h1>🛍️ LuLu Mall Sales Dashboard</h1>
    <p>Customer behaviour, revenue and traffic patterns across Kochi, Thiruvananthapuram and Palakkad (2024–2025).</p></div>""",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No data for the selected filters.")
    st.stop()

c = st.columns(5)
kpi(c[0], "Total revenue", f"₹{df['total_amount'].sum() / 1e6:,.1f} M")
kpi(c[1], "Transactions", f"{len(df):,}")
kpi(c[2], "Avg bill", f"₹{df['total_amount'].mean():,.0f}")
kpi(c[3], "Avg rating", f"{df['customer_rating'].mean():.2f} ⭐")
kpi(c[4], "High spenders", f"{(df['spender_type'] == 'High Spender').mean():.0%}")
st.write("")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Revenue", "👥 Customers", "⏰ Traffic", "🏬 Stores & Branches", "💡 Insights"])

# ------------------------------------------------------------------ revenue
with tab1:
    monthly = df.groupby("month")["total_amount"].sum().div(1e6).reset_index()
    fig = px.area(monthly, x="month", y="total_amount", markers=True,
                  title="Monthly revenue (₹ million)", labels={"total_amount": "Revenue (₹ M)", "month": ""})
    st.plotly_chart(style(fig), width="stretch")

    left, right = st.columns(2)
    area = df.groupby(["month", "store_category"], observed=True)["total_amount"].sum().div(1e6).reset_index()
    fig = px.area(area, x="month", y="total_amount", color="store_category",
                  title="Monthly revenue by category", labels={"total_amount": "₹ M", "month": ""})
    left.plotly_chart(style(fig), width="stretch")
    fest = df.groupby("festival")["total_amount"].mean().reset_index()
    fig = px.bar(fest, x="festival", y="total_amount", color="festival", text_auto=",.0f",
                 title="Average bill: festival vs normal days", labels={"total_amount": "Avg bill (₹)", "festival": ""})
    right.plotly_chart(style(fig).update_layout(showlegend=False), width="stretch")

# ------------------------------------------------------------------ customers
with tab2:
    a, b, c3 = st.columns(3)
    a.plotly_chart(style(px.pie(df, names="gender", hole=0.55, title="Gender share"), 340), width="stretch")
    b.plotly_chart(style(px.pie(df, names="payment_method", hole=0.55, title="Payment method"), 340), width="stretch")
    c3.plotly_chart(style(px.pie(df, names="spender_type", hole=0.55, title="High spender vs normal"), 340), width="stretch")

    left, right = st.columns(2)
    left.plotly_chart(style(px.histogram(df, x="age", nbins=25, title="Age distribution of visitors")), width="stretch")
    rating = df["customer_rating"].round().value_counts().sort_index().reset_index()
    rating.columns = ["rating", "customers"]
    right.plotly_chart(style(px.bar(rating, x="rating", y="customers", text_auto=True,
                                    title="Customer rating distribution")), width="stretch")

    inc = (df.assign(hs=(df["spender_type"] == "High Spender"))
             .groupby("income_band", observed=True)["hs"].mean().mul(100).reset_index())
    st.plotly_chart(style(px.bar(inc, x="income_band", y="hs", text_auto=".0f",
                                 title="% of high spenders by income band",
                                 labels={"hs": "% high spenders", "income_band": ""})), width="stretch")

# ------------------------------------------------------------------ traffic
with tab3:
    traffic = pd.crosstab(df["weekday"], df["visit_hour"]).reindex(DAY_ORDER).fillna(0)
    fig = px.imshow(traffic, aspect="auto", color_continuous_scale="YlOrRd", text_auto=True,
                    title="Visits by weekday and hour", labels=dict(x="Hour of day", y="", color="Visits"))
    st.plotly_chart(style(fig, 420), width="stretch")
    hourly = df["visit_hour"].value_counts().sort_index().reset_index()
    hourly.columns = ["hour", "visits"]
    st.plotly_chart(style(px.line(hourly, x="hour", y="visits", markers=True, title="Visits by hour of day")),
                    width="stretch")

# ------------------------------------------------------------------ stores
with tab4:
    left, right = st.columns(2)
    br = df.groupby("mall_branch", observed=True)["total_amount"].sum().reset_index()
    left.plotly_chart(style(px.pie(br, names="mall_branch", values="total_amount", hole=0.55,
                                   title="Revenue share by branch")), width="stretch")
    cat = (df.groupby("store_category", observed=True)["total_amount"].agg(["sum", "mean"])
             .reset_index().sort_values("sum", ascending=False))
    right.plotly_chart(style(px.bar(cat, x="store_category", y="sum", text_auto=".2s",
                                    title="Total revenue by category (₹)", labels={"sum": "Revenue", "store_category": ""})),
                       width="stretch")
    order = cat.sort_values("mean", ascending=False)["store_category"]
    fig = px.box(df, x="store_category", y="total_amount", color="store_category",
                 category_orders={"store_category": list(order)}, title="Bill amount by store category",
                 labels={"total_amount": "Bill (₹)", "store_category": ""})
    st.plotly_chart(style(fig, 420).update_layout(showlegend=False), width="stretch")
    fig = px.violin(df, x="store_category", y="visit_duration_min", color="store_category", box=True,
                    title="Visit duration by store category (minutes)",
                    labels={"visit_duration_min": "Minutes", "store_category": ""})
    st.plotly_chart(style(fig, 420).update_layout(showlegend=False), width="stretch")

# ------------------------------------------------------------------ insights
with tab5:
    st.subheader("What the data says (updates with filters)")
    top_cat = df.groupby("store_category", observed=True)["total_amount"].sum()
    top_branch = df.groupby("mall_branch", observed=True)["total_amount"].sum()
    fest_avg = df.groupby("festival")["total_amount"].mean()
    peak_day = df["weekday"].value_counts().idxmax()
    peak_hour = int(df["visit_hour"].value_counts().idxmax())
    pay = df["payment_method"].value_counts(normalize=True)
    notes = [
        f"**{top_cat.idxmax()}** earns the most revenue ({top_cat.max() / top_cat.sum():.0%} of the total).",
        f"**{top_branch.idxmax()}** brings {top_branch.max() / top_branch.sum():.0%} of revenue.",
        f"Busiest day is **{peak_day}**, peak hour is **{peak_hour}:00**.",
        f"**{pay.idxmax()}** is the favourite payment method ({pay.max():.0%}).",
    ]
    if {"Festival season", "Normal days"} <= set(fest_avg.index):
        notes.append(f"Average bill is **₹{fest_avg['Festival season']:,.0f}** in festival season vs "
                     f"**₹{fest_avg['Normal days']:,.0f}** on normal days.")
    for n in notes:
        st.markdown(f'<div class="insight">{n}</div>', unsafe_allow_html=True)

    st.subheader("Recommendations")
    st.markdown(
        "- Run big offers in festival months.\n"
        "- Add staff on weekends and during the evening peak.\n"
        "- Aim premium promotions at higher-income customers.\n"
        "- Push Electronics and Fashion, where the revenue is."
    )
    with st.expander("Browse the cleaned data"):
        st.dataframe(df.head(500), width="stretch")
        st.download_button("Download filtered data (CSV)", df.to_csv(index=False).encode(),
                           "lulu_mall_filtered.csv", "text/csv")

st.caption("Built by Rishad PT · Python, Pandas, Plotly & Streamlit · Dataset is simulated.")
