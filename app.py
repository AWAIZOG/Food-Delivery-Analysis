
import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Food Delivery Analytics",
    page_icon="🍔",
    layout="wide"
)

st.title("🍔 Food Delivery Analytics Dashboard")
st.markdown(
    "### Analyzing Food Orders, Revenue and Delivery Performance"
)

# ----------------------------------
# LOAD AND CLEAN DATA
# ----------------------------------

@st.cache_data
def load_data():

    url = "https://raw.githubusercontent.com/Priscilla-Nwachukwu/foodhub-data-analysis/main/foodhub_order.csv"

    data = pd.read_csv(url)

    data.columns = (
        data.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    data["rating"] = pd.to_numeric(
        data["rating"].replace("Not given", None),
        errors="coerce"
    )

    numeric_columns = [
        "cost_of_the_order",
        "food_preparation_time",
        "delivery_time"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data = data.drop_duplicates()

    data = data.dropna(
        subset=[
            "order_id",
            "cost_of_the_order",
            "food_preparation_time",
            "delivery_time"
        ]
    )

    data = data[
        (data["cost_of_the_order"] > 0) &
        (data["food_preparation_time"] > 0) &
        (data["delivery_time"] > 0)
    ]

    return data


df = load_data()

# ----------------------------------
# SIDEBAR FILTERS
# ----------------------------------

st.sidebar.title("Dashboard Filters")

selected_cuisine = st.sidebar.multiselect(
    "Select Cuisine",
    options=sorted(df["cuisine_type"].dropna().unique()),
    default=sorted(df["cuisine_type"].dropna().unique())
)

selected_day = st.sidebar.multiselect(
    "Select Day Type",
    options=sorted(df["day_of_the_week"].dropna().unique()),
    default=sorted(df["day_of_the_week"].dropna().unique())
)

selected_restaurant = st.sidebar.multiselect(
    "Select Restaurant",
    options=sorted(df["restaurant_name"].dropna().unique())
)

# ----------------------------------
# FILTER DATA
# ----------------------------------

filtered = df[
    df["cuisine_type"].isin(selected_cuisine) &
    df["day_of_the_week"].isin(selected_day)
]

if selected_restaurant:
    filtered = filtered[
        filtered["restaurant_name"].isin(selected_restaurant)
    ]

if filtered.empty:

    st.warning("No records found. Please change your filters.")
    st.stop()

# ----------------------------------
# KPI CALCULATIONS
# ----------------------------------

total_orders = len(filtered)

total_revenue = filtered["cost_of_the_order"].sum()

average_order = filtered["cost_of_the_order"].mean()

average_delivery = filtered["delivery_time"].mean()

average_rating = filtered["rating"].mean()

total_restaurants = filtered["restaurant_name"].nunique()

# ----------------------------------
# KPI CARDS
# ----------------------------------

st.subheader("Business Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Orders", f"{total_orders:,}")

col2.metric("Total Order Value", f"${total_revenue:,.2f}")

col3.metric("Average Order Value", f"${average_order:,.2f}")

col4, col5, col6 = st.columns(3)

col4.metric("Average Delivery Time", f"{average_delivery:.1f} min")

col5.metric(
    "Average Customer Rating",
    f"{average_rating:.2f}/5" if pd.notna(average_rating) else "N/A"
)

col6.metric("Active Restaurants", total_restaurants)

st.divider()

# ----------------------------------
# CUISINE ANALYSIS
# ----------------------------------

st.subheader("Cuisine Analysis")

cuisine_data = (
    filtered.groupby("cuisine_type")
    .agg(
        Orders=("order_id", "count"),
        Revenue=("cost_of_the_order", "sum")
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        cuisine_data,
        x="cuisine_type",
        y="Orders",
        color="Orders",
        title="Orders by Cuisine",
        text="Orders"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.pie(
        cuisine_data,
        names="cuisine_type",
        values="Revenue",
        hole=0.45,
        title="Revenue Distribution by Cuisine"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------
# RESTAURANT ANALYSIS
# ----------------------------------

st.subheader("Restaurant Performance")

restaurant_data = (
    filtered.groupby("restaurant_name")
    .agg(
        Orders=("order_id", "count"),
        Revenue=("cost_of_the_order", "sum"),
        Average_Delivery=("delivery_time", "mean")
    )
    .reset_index()
    .sort_values("Orders", ascending=False)
    .head(10)
)

fig = px.bar(
    restaurant_data.sort_values("Orders"),
    x="Orders",
    y="restaurant_name",
    orientation="h",
    color="Revenue",
    title="Top 10 Restaurants by Orders",
    hover_data=["Revenue", "Average_Delivery"]
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------
# DELIVERY ANALYSIS
# ----------------------------------

st.subheader("Delivery Performance")

col1, col2 = st.columns(2)

with col1:

    fig = px.histogram(
        filtered,
        x="delivery_time",
        color="day_of_the_week",
        nbins=20,
        title="Delivery Time Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.box(
        filtered,
        x="day_of_the_week",
        y="delivery_time",
        color="day_of_the_week",
        title="Delivery Time by Day"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------
# CUSTOMER ANALYSIS
# ----------------------------------

st.subheader("Customer Satisfaction")

rated_data = filtered.dropna(subset=["rating"])

if not rated_data.empty:

    fig = px.histogram(
        rated_data,
        x="rating",
        title="Customer Rating Distribution",
        color="rating",
        nbins=5
    )

    st.plotly_chart(fig, use_container_width=True)

else:

    st.info("No customer ratings available for selected filters.")

st.divider()

# ----------------------------------
# DATA TABLE
# ----------------------------------

st.subheader("Order Details")

st.dataframe(
    filtered,
    use_container_width=True
)

# ----------------------------------
# DOWNLOAD BUTTON
# ----------------------------------

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Dataset",
    data=csv,
    file_name="food_delivery_data.csv",
    mime="text/csv"
)

st.success("Food Delivery Analytics Dashboard loaded successfully!")
