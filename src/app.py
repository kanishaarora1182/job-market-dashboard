import streamlit as st
import pandas as pd


# Page title
st.title("Job Market Analytics Dashboard")

# Load cleaned CSV
df = pd.read_csv("data/cleaned_jobs.csv")

# Total jobs
st.subheader("Overview")
st.write(f"Total job postings: {len(df)}")

df["date_posted"] = pd.to_datetime(df["date_posted"], errors="coerce", utc=True).dt.tz_localize(None)
# Keep only USA jobs (based on location text)
df = df[
    df["location"].str.contains("USA|United States|CA|NY|TX|WA|IL|PA|GA|FL", na=False)
]

# Keep only jobs from the last 7 days
cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=7)
df = df[df["date_posted"] >= cutoff_date]

# --- FILTER SECTION ---
st.subheader("Filters")

# Location filter
# Full list of US states
US_STATES = [
    "Alabama","Alaska","Arizona","Arkansas","California","Colorado","Connecticut","Delaware",
    "Florida","Georgia","Hawaii","Idaho","Illinois","Indiana","Iowa","Kansas","Kentucky",
    "Louisiana","Maine","Maryland","Massachusetts","Michigan","Minnesota","Mississippi",
    "Missouri","Montana","Nebraska","Nevada","New Hampshire","New Jersey","New Mexico",
    "New York","North Carolina","North Dakota","Ohio","Oklahoma","Oregon","Pennsylvania",
    "Rhode Island","South Carolina","South Dakota","Tennessee","Texas","Utah","Vermont",
    "Virginia","Washington","West Virginia","Wisconsin","Wyoming"
]

locations = ["All"] + US_STATES + ["Remote"]
selected_location = st.selectbox("Filter by State / Location", locations)


# Company filter
companies = ["All"] + sorted(df["company"].dropna().unique().tolist())
selected_company = st.selectbox("Filter by Company", companies)

# Date filter
min_date = df["date_posted"].min()
max_date = df["date_posted"].max()

start_date = st.date_input("Start Date", value=min_date)
end_date = st.date_input("End Date", value=max_date)

# --- APPLY FILTERS ---
filtered_df = df.copy()

# Apply location filter

if selected_location != "All":
    if selected_location == "Remote":
        filtered_df = filtered_df[filtered_df["state_location"].str.contains("Remote", case=False, na=False)]
    else:
        filtered_df = filtered_df[
            filtered_df["state_location"].str.contains(selected_location, case=False, na=False)
        ]

# Apply company filter
if selected_company != "All":
    filtered_df = filtered_df[filtered_df["company"] == selected_company]

# Apply date filter
if start_date and end_date:
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)

    filtered_df = filtered_df[
        (filtered_df["date_posted"] >= start_date) &
        (filtered_df["date_posted"] <= end_date)
    ]
    if filtered_df.empty:
     st.warning("No data available for selected filters. Try adjusting filters.")

    if not filtered_df.empty:


# Search bar
       search = st.text_input("Search Job Title")

if search:
    filtered_df = filtered_df[
        filtered_df["title"].str.contains(search, case=False, na=False)
    ]

# Show count
st.write(f"Filtered job postings: {len(filtered_df)}")

# Handle empty data (THIS is where else logic belongs)
if filtered_df.empty:
    st.warning("No data available. Try adjusting filters.")
else:
    st.write(filtered_df.head())

# KPI section
st.subheader("Key Metrics")

col1, col2, col3 = st.columns(3)

col1.metric("Jobs", len(filtered_df))
col2.metric("Companies", filtered_df["company"].nunique())
col3.metric("Locations", filtered_df["location"].nunique())

    
# charts
# Top job titles
import altair as alt

st.subheader("Top Job Titles")

top_titles = filtered_df["title"].value_counts().head(10).reset_index()
top_titles.columns = ["title", "count"]

# shorten long titles
top_titles["title"] = top_titles["title"].apply(
    lambda x: x[:40] + "..." if len(x) > 40 else x
)

if not top_titles.empty:
    chart = alt.Chart(top_titles).mark_bar().encode(
        x=alt.X("count:Q", title="Number of Jobs"),
        y=alt.Y("title:N", sort="-x", title="Job Title"),
        color=alt.Color("count:Q", scale=alt.Scale(scheme="blues")),
        tooltip=["title", "count"]
    )

    st.altair_chart(chart, use_container_width=True)
else:
    st.info("No job title data to display")

# Top locations
st.subheader("Top Locations")

top_locations = filtered_df["location"].value_counts().head(10).reset_index()
top_locations.columns = ["location", "count"]

if not top_locations.empty:
    chart = alt.Chart(top_locations).mark_bar().encode(
        x=alt.X("count:Q", title="Number of Jobs"),
        y=alt.Y("location:N", sort="-x", title="Location"),
        color=alt.Color("count:Q", scale=alt.Scale(scheme="blues")),
        tooltip=["location", "count"]
    )

    st.altair_chart(chart, use_container_width=True)
else:
    st.info("No location data to display")

# top companies
st.subheader("Top Companies")

top_companies = filtered_df["company"].value_counts().head(10).reset_index()
top_companies.columns = ["company", "count"]

if not top_companies.empty:
    chart = alt.Chart(top_companies).mark_bar().encode(
    x="count:Q",
    y=alt.Y("company:N", sort="-x"),
    color=alt.Color("count:Q", scale=alt.Scale(scheme="greens")),
    tooltip=["company", "count"]
    )

    st.altair_chart(chart, use_container_width=True)
else:
    st.info("No location data to display")

# Raw data table
st.subheader("Job Listings")
st.dataframe(filtered_df)

