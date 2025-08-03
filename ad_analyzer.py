# import streamlit as st
# import pandas as pd
# import matplotlib.pyplot as plt

# def calculate_metrics(df):
#     df['CTR (%)'] = (df['Clicks'] / df['Impressions']) * 100
#     df['CPC'] = df['Cost'] / df['Clicks']
#     df['CPA'] = df['Cost'] / df['Conversions']
#     return df

# def recommend_budget(df):
#     total_cost = df['Cost'].sum()
#     df['Performance Score'] = df['CTR (%)'] / df['CPA']
#     df['Recommended Budget (%)'] = (df['Performance Score'] / df['Performance Score'].sum()) * 100
#     df['Recommended Budget'] = (df['Recommended Budget (%)'] / 100) * total_cost
#     return df[['Channel', 'Recommended Budget (%)', 'Recommended Budget']]

# def plot_kpis(df):
#     fig, ax = plt.subplots(1, 3, figsize=(18, 5))
#     ax[0].bar(df['Channel'], df['CTR (%)'], color='skyblue')
#     ax[0].set_title("CTR (%) by Channel")

#     ax[1].bar(df['Channel'], df['CPC'], color='orange')
#     ax[1].set_title("CPC by Channel")

#     ax[2].bar(df['Channel'], df['CPA'], color='green')
#     ax[2].set_title("CPA by Channel")

#     st.pyplot(fig)

# st.title("📊 Ad Performance Analyzer & Budget Recommender")

# uploaded_file = st.file_uploader("Upload Campaign CSV", type=["csv"])

# if uploaded_file is not None:
#     df = pd.read_csv(uploaded_file)
#     st.subheader("Raw Data")
#     st.dataframe(df)

#     try:
#         df_metrics = calculate_metrics(df.copy())
#         st.subheader("📈 Campaign Metrics")
#         st.dataframe(df_metrics)

#         st.subheader("📊 KPI Visuals")
#         plot_kpis(df_metrics)

#         st.subheader("💰 Budget Recommendations")
#         recommendations = recommend_budget(df_metrics.copy())
#         st.dataframe(recommendations)

#     except Exception as e:
#         st.error(f"Error: {e}")

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import re

# Page setup
st.set_page_config(page_title="📈 Ad Campaign Analyzer", layout="wide")
st.title("📊 Ad Campaign Analyzer")
st.markdown("Upload your ad performance dataset to analyze trends, performance metrics, and more.")

# Upload
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    # Cleaning & Preprocessing
    st.subheader("🧹 Cleaning & Preprocessing")
    df.columns = df.columns.str.strip().str.replace(" ", "_")

    # Clean cost column
    df["Cost"] = df["Cost"].astype(str).str.replace(r"[^\d.]", "", regex=True)
    df["Cost"] = pd.to_numeric(df["Cost"], errors='coerce')
    df["Spent"] = df["Cost"]  # Alias for readability

    # Clean and convert numeric columns
    num_cols = ["Clicks", "Impressions", "Leads", "Conversions", "Sale_Amount"]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Parse and standardize dates
    df["Ad_Date"] = pd.to_datetime(df["Ad_Date"], errors='coerce', dayfirst=True)

    # Normalize text columns
    df["Device"] = df["Device"].astype(str).str.strip().str.lower()
    df["Location"] = df["Location"].astype(str).str.strip().str.title()

    # Clean Campaign_Name and Keyword
    df['Campaign_Name'] = df['Campaign_Name'].astype(str).str.lower().str.replace(r'[^a-z\s]', '', regex=True).str.strip()
    df['Keyword'] = df['Keyword'].astype(str).str.lower().str.replace(r'[^a-z\s]', '', regex=True).str.strip()

    # Calculate Conversion Rate
    if "Conversion_Rate" not in df.columns or df["Conversion_Rate"].isnull().all():
        df["Conversion_Rate"] = df.apply(
            lambda row: row["Conversions"] / row["Clicks"]
            if pd.notnull(row["Conversions"]) and pd.notnull(row["Clicks"]) and row["Clicks"] != 0
            else np.nan,
            axis=1,
        )

    # Summary
    st.success("✅ Dataset cleaned successfully!")
    st.markdown(f"**Number of records considered:** `{len(df)}`")
    st.dataframe(df.head(10))

    # Key Metrics
    st.subheader("📌 Key Metrics")
    col1, col2, col3 = st.columns(3)
    col1.metric("🖱️ Total Clicks", int(df["Clicks"].sum()))
    col2.metric("🔁 Total Conversions", int(df["Conversions"].sum()))
    col3.metric("💰 Total Revenue (₹)", f"{df['Sale_Amount'].sum():,.2f}")

    # 📈 Conversion Rate Over Time
    st.subheader("📈 Conversion Rate Over Time")
    df_plot = df[["Ad_Date", "Conversion_Rate"]].dropna().sort_values("Ad_Date")

    if not df_plot.empty:
        fig1, ax1 = plt.subplots(figsize=(10, 4))
        ax1.plot(df_plot["Ad_Date"], df_plot["Conversion_Rate"], marker='o', linestyle='-', color='purple')
        ax1.set_xlabel("Date")
        ax1.set_ylabel("Conversion Rate")
        ax1.set_title("Conversion Rate Trend")
        ax1.grid(True)
        st.pyplot(fig1)
    else:
        st.warning("⚠️ Not enough data to plot conversion trend.")

    # 🎯 Derived Metrics: CTR, CPC, CPA
    st.subheader("📊 Custom Top-N Analysis with Derived Metrics")

    # Add derived columns to original DataFrame
    df["CTR (%)"] = (df["Clicks"] / df["Impressions"].replace(0, pd.NA)) * 100
    df["CPC"] = df["Spent"] / df["Clicks"].replace(0, pd.NA)
    df["CPA"] = df["Spent"] / df["Conversions"].replace(0, pd.NA)

    grouping_option = st.selectbox("Group by:", ["Campaign_Name", "Device", "Location", "Keyword"])
    metric_option = st.selectbox(
        "Metric to rank by:",
        ["Clicks", "Conversions", "Sale_Amount", "CTR (%)", "CPC", "CPA"]
    )
    top_n = st.slider("Select Top N", min_value=3, max_value=20, value=10)

    if grouping_option in df.columns and metric_option in df.columns:
        # Use mean for derived %, CPC, CPA; sum otherwise
        agg_func = "mean" if metric_option in ["CTR (%)", "CPC", "CPA"] else "sum"
        agg_df = df.groupby(grouping_option)[metric_option].agg(agg_func)

        # Sort logic
        ascending = True if metric_option in ["CPC", "CPA"] else False
        top_df = agg_df.sort_values(ascending=ascending).head(top_n)

        st.markdown(f"**Top {top_n} {grouping_option.replace('_', ' ').title()} by {metric_option}**")
        st.dataframe(top_df.reset_index())

        fig_top, ax_top = plt.subplots()
        top_df.sort_values().plot(kind='barh', ax=ax_top, legend=False, color='seagreen')
        ax_top.set_title(f"Top {top_n} {grouping_option.replace('_', ' ').title()} by {metric_option}")
        ax_top.set_xlabel(metric_option)
        ax_top.set_ylabel(grouping_option.replace('_', ' ').title())
        st.pyplot(fig_top)

else:
    st.info("📂 Please upload a CSV file to begin analysis.")
