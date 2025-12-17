import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------------
# Page Config
# ----------------------------------
st.set_page_config(
    page_title="Airline Operations Analytics",
    layout="wide"
)

st.title("✈️ Airline Delay Analytics Web App")
st.caption("Teaching example: Temporal • Deviation • Network • Distribution")
st.caption("Satya's Neural Lab")
# ----------------------------------
# Load & Prepare Data
# ----------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("Airline_dataset.csv")

    # Convert date
    df["FL_DATE"] = pd.to_datetime(df["FL_DATE"])

    # Temporal features
    df["Year"] = df["FL_DATE"].dt.year
    df["Month"] = df["FL_DATE"].dt.month

    return df

df = load_data()

# ----------------------------------
# Sidebar Filters
# ----------------------------------
st.sidebar.header("Filters")

year_range = st.sidebar.slider(
    "Select Year Range",
    int(df["Year"].min()),
    int(df["Year"].max()),
    (int(df["Year"].min()), int(df["Year"].max()))
)

# ----------------------------------
# Apply Filters
# ----------------------------------
filtered_df = df[
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1])
]

# ----------------------------------
# Tabs
# ----------------------------------
tabs = st.tabs([
    "Temporal",
    "Deviation",
    "Network",
    "Distribution",
    "Application"
])

# ----------------------------------
#so we're going to analyze flight delays from multiple perspectives.

# TEMPORAL ANALYSIS
# ----------------------------------
with tabs[0]:
    st.subheader("Temporal Delay Trends")

    temporal_df = (
        filtered_df
        .groupby("FL_DATE")["ARR_DELAY"]
        #First, we group the data by flight date and calculate the average arrival delay.
        .mean()
        .reset_index()
    )
#This aggregation smooths millions of flights into a single daily signal.”
#“Now we visualize this using a line chart. 
    fig = px.line(
        temporal_df,
        x="FL_DATE",
        y="ARR_DELAY",
        title="Average Arrival Delay Over Time"
    )

    st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# DEVIATION ANALYSIS
#“Here, we plot departure delay against arrival delay.
#Each point represents a flight

# ----------------------------------
with tabs[1]:
    st.subheader("Schedule Deviation Analysis")

    sample_df = filtered_df.sample(
        min(5000, len(filtered_df)),
        random_state=42
    )

    fig = px.scatter(
        sample_df,
        x="DEP_DELAY",
        y="ARR_DELAY",
        opacity=0.4,
        title="Departure Delay vs Arrival Delay"
    )

    st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# NETWORK ANALYSIS
#This table highlights high-traffic airports that are most likely to propagate delays
# ----------------------------------
with tabs[2]:
    st.subheader("Airport Network Congestion")

    network_df = (
        filtered_df
        .groupby("ORIGIN_AIRPORT")
        .agg(
            flights=("FL_DATE", "count"),
            avg_arr_delay=("ARR_DELAY", "mean")
        )
        .sort_values("flights", ascending=False)
        .head(15)
        .reset_index()
    )

    st.dataframe(network_df, use_container_width=True)

# ----------------------------------
# DISTRIBUTION ANALYSIS
#Notice the long tail. Extreme delays, even if rare, drive customer dissatisfaction
# ----------------------------------
with tabs[3]:
    st.subheader("Arrival Delay Distribution")

    fig = px.histogram(
        filtered_df,
        x="ARR_DELAY",
        nbins=100,
        title="Distribution of Arrival Delays"
    )

    st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# APPLICATION / INSIGHTS
#This app isn’t just about charts.
#It helps airlines decide where to invest, when to staff up, and which routes are high risk

# ----------------------------------
with tabs[4]:
    st.subheader("Operational Insights")

    worst_airports = (
        filtered_df
        .groupby("ORIGIN_AIRPORT")["ARR_DELAY"]
        .mean()
        .sort_values(ascending=False)
        .head(5)
    )

    st.markdown("### Highest Average Delay Airports")
    st.dataframe(worst_airports.reset_index())

    st.markdown("""
    **How this app is used:**
    - Identify airports causing systemic delays
    - Adjust scheduling during peak congestion years
    - Improve operational planning and customer experience
    """)

# ----------------------------------
# Data Preview
# ----------------------------------
with st.expander("View Raw Data"):
    st.dataframe(filtered_df.head(100))
