
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import glob

st.set_page_config(
    page_title="Google Play Store Analytics",
    page_icon="📱",
    layout="wide"
)

# ---------- HEADER ----------
st.title("📱 Google Play Store Analytics")
st.markdown("### Android App Market Insights & Business Intelligence")
st.caption("OASIS INFOBYTE | Data Analytics | Level 2")

# ---------- LOAD APP DATA ----------
file_path = "outputs/google_play_store_cleaned.csv"

if not os.path.exists(file_path):
    st.error(f"Dataset not found: {file_path}")
    st.stop()

df = pd.read_csv(file_path)

# ---------- DATA CLEANING ----------
def numeric_column(series):
    return pd.to_numeric(
        series.astype(str).str.replace(r"[^0-9.]", "", regex=True),
        errors="coerce"
    )

for col in ["Reviews", "Installs", "Price", "Rating"]:
    if col in df.columns:
        df[col] = numeric_column(df[col])

if "Size" in df.columns:
    df["Size_MB"] = (
        df["Size"].astype(str)
        .str.replace("M", "", regex=False)
        .str.replace("k", "", regex=False)
    )
    df["Size_MB"] = pd.to_numeric(
        df["Size_MB"], errors="coerce"
    )

# ---------- SIDEBAR ----------
st.sidebar.title("🎛️ Dashboard Filters")

if "Category" in df.columns:
    available_categories = sorted(
        df["Category"].dropna().unique()
    )
    selected_categories = st.sidebar.multiselect(
        "Select Categories",
        available_categories,
        default=available_categories
    )
    filtered_df = df[
        df["Category"].isin(selected_categories)
    ].copy()
else:
    filtered_df = df.copy()

# ---------- KPI ----------
st.subheader("📊 Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Apps", f"{len(filtered_df):,}")

if "Rating" in filtered_df.columns:
    c2.metric(
        "Average Rating",
        round(filtered_df["Rating"].mean(), 2)
    )

if "Reviews" in filtered_df.columns:
    c3.metric(
        "Total Reviews",
        f"{filtered_df['Reviews'].sum():,.0f}"
    )

if "Installs" in filtered_df.columns:
    c4.metric(
        "Total Installs",
        f"{filtered_df['Installs'].sum():,.0f}"
    )

st.divider()

# ---------- CATEGORY ANALYSIS ----------
st.header("1. 📂 Category Analysis")

if "Category" in filtered_df.columns:
    category_data = (
        filtered_df["Category"]
        .value_counts()
        .reset_index()
    )
    category_data.columns = ["Category", "Apps"]

    fig = px.bar(
        category_data,
        x="Category",
        y="Apps",
        title="App Distribution Across Categories",
        color="Apps",
        template="plotly_white"
    )
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

# ---------- RATINGS ANALYSIS ----------
st.header("2. ⭐ Ratings Analysis")

if "Rating" in filtered_df.columns:
    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(
            filtered_df,
            x="Rating",
            nbins=20,
            title="Distribution of App Ratings",
            template="plotly_white"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        if "Category" in filtered_df.columns:
            rating_category = (
                filtered_df.groupby("Category")["Rating"]
                .mean()
                .reset_index()
            )
            fig = px.bar(
                rating_category,
                x="Category",
                y="Rating",
                title="Average Rating by Category",
                template="plotly_white"
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

# ---------- SIZE VS INSTALLS ----------
st.header("3. 📦 App Size vs Installs")

if {"Size_MB", "Installs"}.issubset(filtered_df.columns):
    size_data = filtered_df.dropna(
        subset=["Size_MB", "Installs"]
    )
    size_data = size_data[
        (size_data["Size_MB"] > 0) &
        (size_data["Installs"] > 0)
    ]

    if not size_data.empty:
        fig = px.scatter(
            size_data,
            x="Size_MB",
            y="Installs",
            color="Category" if "Category" in size_data.columns else None,
            hover_name="App" if "App" in size_data.columns else None,
            title="App Size vs Number of Installs",
            template="plotly_white"
        )
        fig.update_yaxes(type="log")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No valid Size and Installs data available.")
else:
    st.info("Size or Installs column is unavailable.")

# ---------- FREE VS PAID ----------
st.header("4. 💰 Free vs Paid Apps")

if "Type" in filtered_df.columns:
    type_data = (
        filtered_df["Type"]
        .value_counts()
        .reset_index()
    )
    type_data.columns = ["Type", "Apps"]

    fig = px.pie(
        type_data,
        names="Type",
        values="Apps",
        title="Free vs Paid App Distribution",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------- PRICING ANALYSIS ----------
st.header("5. 💵 Pricing Analysis")

if "Price" in filtered_df.columns:
    paid_apps = filtered_df[
        filtered_df["Price"] > 0
    ].copy()

    if not paid_apps.empty:
        fig = px.histogram(
            paid_apps,
            x="Price",
            nbins=30,
            title="Price Distribution of Paid Apps",
            template="plotly_white"
        )
        st.plotly_chart(fig, use_container_width=True)

        if {"Category", "Installs"}.issubset(paid_apps.columns):
            paid_apps["Estimated_Revenue"] = (
                paid_apps["Price"] * paid_apps["Installs"]
            )

            revenue = (
                paid_apps.groupby("Category")[
                    "Estimated_Revenue"
                ].sum()
                .reset_index()
                .sort_values(
                    "Estimated_Revenue", ascending=False
                )
            )

            st.subheader("Estimated Revenue by Category")
            st.caption(
                "Estimate = Listed app price × reported installs. "
                "This is not actual revenue."
            )

            fig = px.bar(
                revenue,
                x="Category",
                y="Estimated_Revenue",
                title="Estimated Revenue by Category",
                template="plotly_white"
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No paid apps found in selected categories.")

# ---------- SENTIMENT ANALYSIS ----------
st.header("6. 😊 User Review Sentiment Analysis")

# Find a separate reviews CSV automatically
review_df = None
review_file = None

csv_files = (
    glob.glob("data/*.csv") +
    glob.glob("outputs/*.csv")
)

for csv_file in csv_files:
    if os.path.abspath(csv_file) == os.path.abspath(file_path):
        continue

    try:
        temp = pd.read_csv(csv_file, nrows=5)
        cols = {c.lower().strip(): c for c in temp.columns}

        if "sentiment" in cols and (
            "app" in cols or "translated_review" in cols
        ):
            review_df = pd.read_csv(csv_file)
            review_file = csv_file
            break

        if "translated_review" in cols and "app" in cols:
            review_df = pd.read_csv(csv_file)
            review_file = csv_file
            break

    except Exception:
        continue

if review_df is not None:
    review_df.columns = review_df.columns.str.strip()
    review_cols = {
        c.lower(): c for c in review_df.columns
    }

    sentiment_col = review_cols.get("sentiment")
    text_col = review_cols.get("translated_review")
    app_col = review_cols.get("app")

    if sentiment_col is None and text_col:
        try:
            from textblob import TextBlob

            review_df["Sentiment"] = (
                review_df[text_col].fillna("").apply(
                    lambda x: (
                        "Positive" if TextBlob(x).sentiment.polarity > 0
                        else "Negative" if TextBlob(x).sentiment.polarity < 0
                        else "Neutral"
                    )
                )
            )
            sentiment_col = "Sentiment"

        except ImportError:
            st.warning(
                "Install TextBlob using: pip install textblob"
            )

    if sentiment_col:
        st.success(f"Reviews dataset loaded: {review_file}")

        sentiment_data = (
            review_df[sentiment_col]
            .dropna()
            .astype(str)
            .str.title()
            .value_counts()
            .reset_index()
        )
        sentiment_data.columns = ["Sentiment", "Reviews"]

        col1, col2 = st.columns(2)

        with col1:
            fig = px.pie(
                sentiment_data,
                names="Sentiment",
                values="Reviews",
                title="Positive vs Negative vs Neutral Reviews",
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                sentiment_data,
                x="Sentiment",
                y="Reviews",
                title="Review Sentiment Distribution",
                template="plotly_white"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Sentiment by category
        if app_col and "App" in df.columns and "Category" in df.columns:
            sentiment_apps = review_df[[app_col, sentiment_col]].copy()
            sentiment_apps.columns = ["App", "Sentiment"]

            sentiment_apps = sentiment_apps.merge(
                df[["App", "Category"]].drop_duplicates(),
                on="App",
                how="left"
            )

            sentiment_category = (
                sentiment_apps.groupby(
                    ["Category", "Sentiment"]
                )
                .size()
                .reset_index(name="Reviews")
            )

            fig = px.bar(
                sentiment_category,
                x="Category",
                y="Reviews",
                color="Sentiment",
                barmode="group",
                title="Sentiment Analysis by Category"
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Sentiment column or review text unavailable.")

else:
    st.warning(
        "Separate user reviews CSV not found. "
        "Add the Google Play Store reviews dataset "
        "inside the data folder to enable sentiment analysis."
    )


# ---------- SENTIMENT ANALYSIS ----------
st.header("6. 😊 User Review Sentiment Analysis")

review_path = "data/googleplaystore_user_reviews.csv"

if os.path.exists(review_path):
    review_df = pd.read_csv(review_path)
    review_df.columns = review_df.columns.str.strip()

    sentiment_col = "Sentiment" if "Sentiment" in review_df.columns else None
    app_col = "App" if "App" in review_df.columns else None

    if sentiment_col:
        review_df = review_df.dropna(subset=[sentiment_col])

        sentiment_data = (
            review_df[sentiment_col]
            .value_counts()
            .reindex(["Positive", "Negative", "Neutral"], fill_value=0)
            .rename_axis("Sentiment")
            .reset_index(name="Reviews")
        )

        col1, col2 = st.columns(2)

        with col1:
            fig = px.pie(
                sentiment_data,
                names="Sentiment",
                values="Reviews",
                title="Positive vs Negative vs Neutral Reviews",
                hole=0.4
            )
            st.plotly_chart(
    fig,
    use_container_width=True,
    key="sentiment_pie_chart"
)

        with col2:
            fig = px.bar(
                sentiment_data,
                x="Sentiment",
                y="Reviews",
                title="Review Sentiment Distribution",
                template="plotly_white"
            )
            st.plotly_chart(
    fig,
    use_container_width=True,
    key="unique_chart_437"
)

        if app_col and "App" in df.columns and "Category" in df.columns:
            sentiment_apps = review_df[[app_col, sentiment_col]].copy()
            sentiment_apps.columns = ["App", "Sentiment"]

            sentiment_apps = sentiment_apps.merge(
                df[["App", "Category"]].drop_duplicates(),
                on="App",
                how="left"
            )

            sentiment_category = (
                sentiment_apps.groupby(["Category", "Sentiment"])
                .size()
                .reset_index(name="Reviews")
            )

            fig = px.bar(
                sentiment_category,
                x="Category",
                y="Reviews",
                color="Sentiment",
                barmode="group",
                title="Sentiment Analysis by Category"
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(
    fig,
    use_container_width=True,
    key="unique_chart_468"
)

    else:
        st.warning("Sentiment column not found in reviews dataset.")


else:
    st.error("Reviews CSV not found inside data folder.")


# ---------- DATA PREVIEW ----------
st.header("7. 📋 Dataset Preview")

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

st.caption("Google Play Store Analysis | OASIS INFOBYTE")


# ---------- DATA PREVIEW ----------
st.header("7. 📋 Dataset Preview")

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

st.caption("Google Play Store Analysis | OASIS INFOBYTE")
