import streamlit as st
import pandas as pd
import plotly.express as px

# --- Streamlit Title ---
st.title("Universities in Lebanon")

# --- Load Data with Loading Spinner ---
@st.cache_data
def load_data():
    df = pd.read_csv("dataset_leb_edu.csv")
    df["Area"] = df["refArea"].apply(lambda x: x.split("/")[-1].replace("_", " ").replace("%27", ""))
    return df

with st.spinner("Loading data..."):
    df = load_data()

# --- Summarize universities by Area ---
map_data = df.groupby("Area", as_index=False)[
    ["Nb of universities by type - Lebanese University branches",
     "Nb of universities by type - Private universities"]
].sum()

# Add total universities
map_data["Total Universities"] = (
    map_data["Nb of universities by type - Lebanese University branches"] +
    map_data["Nb of universities by type - Private universities"]
)

# --- Approximate coordinates ---
coordinates = {
    "Mount Lebanon Governorate": (33.8333, 35.6667),
    "South Governorate": (33.2729, 35.2038),
    "North Governorate": (34.4367, 35.8497),
    "Akkar Governorate": (34.5392, 36.1316),
    "Beirut Governorate": (33.8938, 35.5018),
    "Baalbek-Hermel Governorate": (34.0058, 36.2181),
    "Bekaa Governorate": (33.8467, 35.9019),
    "Nabatieh Governorate": (33.3772, 35.4839),
    "Baabda District": (33.8333, 35.5667),
    "Byblos District": (34.1211, 35.6481),
    "Zahle District": (33.85, 35.9167)
}

map_data["lat"] = map_data["Area"].map(lambda x: coordinates.get(x, (None, None))[0])
map_data["lon"] = map_data["Area"].map(lambda x: coordinates.get(x, (None, None))[1])
map_data = map_data.dropna(subset=["lat", "lon"])

# --- Bubble Map Filters ---
uni_type = st.selectbox("Select Type", ["All", "Public", "Private"])

if uni_type == "Public":
    map_data["Nb_universities"] = map_data["Nb of universities by type - Lebanese University branches"]
elif uni_type == "Private":
    map_data["Nb_universities"] = map_data["Nb of universities by type - Private universities"]
else:
    map_data["Nb_universities"] = map_data["Total Universities"]

area_filter = st.selectbox("Select Area", ["All"] + sorted(map_data["Area"].unique()))

if area_filter != "All":
    filtered_data = map_data[map_data["Area"] == area_filter]
else:
    filtered_data = map_data.copy()

# Checkbox to show raw data for map
if st.checkbox("Show Raw Data for Map"):
    st.subheader("Underlying Data for Bubble Map")
    st.dataframe(filtered_data)

# --- Bubble Map ---
fig = px.scatter_mapbox(
    filtered_data,
    lat="lat",
    lon="lon",
    size="Nb_universities",
    color="Nb_universities",
    hover_name="Area",
    hover_data={
        "Nb_universities": True,
        "Nb of universities by type - Lebanese University branches": True,
        "Nb of universities by type - Private universities": True,
        "lat": False,
        "lon": False
    },
    text="Area",
    zoom=7,
    height=700
)

fig.update_layout(mapbox_style="open-street-map")
fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})

st.plotly_chart(fig)

# --- Dynamic Bubble Map Insights ---
st.subheader("Insights for Bubble Map")
if filtered_data.empty:
    st.write("No universities to display for the selected filters.")
else:
    total_unis = filtered_data["Nb_universities"].sum()
    st.markdown(f"- Total universities displayed: **{total_unis}**")

# --- Sunburst Section ---
st.header("Sunburst: Universities by Area and Type")

# Reshape for sunburst
sunburst_data = map_data.melt(
    id_vars=["Area"],
    value_vars=[
        "Nb of universities by type - Lebanese University branches",
        "Nb of universities by type - Private universities"
    ],
    var_name="University Type",
    value_name="Count"
)

sunburst_data["University Type"] = sunburst_data["University Type"].replace({
    "Nb of universities by type - Lebanese University branches": "Public",
    "Nb of universities by type - Private universities": "Private"
})

# Sunburst filter
sunburst_area = st.selectbox("Select Area for Sunburst", ["All"] + sorted(map_data["Area"].unique()))
if sunburst_area != "All":
    sunburst_filtered = sunburst_data[sunburst_data["Area"] == sunburst_area]
else:
    sunburst_filtered = sunburst_data.copy()

# Sunburst chart
fig_sunburst = px.sunburst(
    sunburst_filtered,
    path=["Area", "University Type"],
    values="Count",
    color="Count",
    color_continuous_scale="Viridis",
    title="Sunburst: Universities by Area and Type"
)

st.plotly_chart(fig_sunburst)

# Checkbox to show underlying data for sunburst
if st.checkbox("Show Raw Data for Sunburst"):
    st.subheader("Underlying Data for Sunburst")
    st.dataframe(sunburst_filtered.reset_index(drop=True))

# --- Dynamic Sunburst Insights ---
st.subheader("Insights for Sunburst")
if sunburst_filtered.empty:
    st.write("No universities to display for the selected area.")
else:
    insights = []
    for area in sunburst_filtered["Area"].unique():
        df_area = sunburst_filtered[sunburst_filtered["Area"] == area]
        public = int(df_area[df_area["University Type"]=="Public"]["Count"].sum())
        private = int(df_area[df_area["University Type"]=="Private"]["Count"].sum())
        if public > private:
            insights.append(f"- In **{area}**, public universities are more prevalent ({public} vs {private}).")
        elif private > public:
            insights.append(f"- In **{area}**, private universities are more prevalent ({private} vs {public}).")
        else:
            insights.append(f"- In **{area}**, public and private universities are roughly equal ({public} each).")
    st.markdown("\n".join(insights))
