import streamlit as st
from PIL import Image
import tempfile
import pandas as pd
import pydeck as pdk

from vision import analyze_image
from geo import extract_geo_info, get_bounds
from llm import generate_answer

st.set_page_config(layout="wide")

st.title("🌍 Satellite AI Analyzer")

uploaded_file = st.file_uploader("Upload satellite image")

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, use_container_width=True)

    # Save temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".tif") as tmp:
        tmp.write(uploaded_file.getvalue())
        path = tmp.name

    st.session_state["path"] = path

    # 🔥 Analyze button
    if st.button("Analyze Image"):
        with st.spinner("Analyzing..."):
            analysis = analyze_image(image)
            lat, lon, location = extract_geo_info(path)
            bounds = get_bounds(path)

            st.session_state["analysis"] = analysis
            st.session_state["lat"] = lat
            st.session_state["lon"] = lon
            st.session_state["location"] = location
            st.session_state["bounds"] = bounds

# ================= DISPLAY =================

if "analysis" in st.session_state:

    data = st.session_state["analysis"]

    st.header("📊 Analysis Results")

    # 🔹 ROW 1 → TWO COLUMNS
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📍 Geo Info")
        st.write(f"Latitude: {st.session_state['lat']}")
        st.write(f"Longitude: {st.session_state['lon']}")
        st.write(f"Location: {st.session_state['location']}")

    with col2:
        st.subheader("🧠 Scene Insights")
        st.write(f"Scene Type: {data['scene']}")
        st.write(f"Confidence: {data['confidence']} %")
        st.write(f"Vegetation Index: {data['vegetation']}")
        st.write(f"Cloud Coverage: {data['clouds']} %")

    # 🔹 ROW 2 → LAND BREAKDOWN
    st.subheader("📊 Land Type Breakdown")

    breakdown = data["breakdown"]

    df = pd.DataFrame({
        "Land Type": list(breakdown.keys()),
        "Percentage": list(breakdown.values())
    })

    st.bar_chart(df.set_index("Land Type"))

    # 🔹 ROW 3 → ADVANCED MAP (WITH POLYGON 🔥)
    st.subheader("🗺️ Location Map")

    bounds = st.session_state["bounds"]

    polygon = [[
        [bounds.left, bounds.bottom],
        [bounds.left, bounds.top],
        [bounds.right, bounds.top],
        [bounds.right, bounds.bottom]
    ]]

    polygon_layer = pdk.Layer(
        "PolygonLayer",
        data=[{"polygon": polygon[0]}],
        get_polygon="polygon",
        get_fill_color=[255, 0, 0, 40],
        get_line_color=[255, 0, 0],
        line_width_min_pixels=3,
    )

    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=[{
            "lat": st.session_state["lat"],
            "lon": st.session_state["lon"]
        }],
        get_position='[lon, lat]',
        get_color='[255, 0, 0]',
        get_radius=150,
    )

    view_state = pdk.ViewState(
        latitude=st.session_state["lat"],
        longitude=st.session_state["lon"],
        zoom=10,
        pitch=0,
    )

    import folium
    from streamlit_folium import st_folium

    st.subheader("🗺️ Location Map")

    lat = st.session_state["lat"]
    lon = st.session_state["lon"]
    bounds = st.session_state["bounds"]

    # Create map (satellite style 🔥)
    m = folium.Map(
        location=[lat, lon],
        zoom_start=12,
        tiles="Esri.WorldImagery"   # 🛰️ REAL satellite view
    )

    # Add red point
    folium.Marker(
        [lat, lon],
        popup="Center Location",
        icon=folium.Icon(color="red")
    ).add_to(m)

    # Add bounding box
    bbox = [
        [bounds.bottom, bounds.left],
        [bounds.top, bounds.left],
        [bounds.top, bounds.right],
        [bounds.bottom, bounds.right],
        [bounds.bottom, bounds.left]
    ]

    folium.PolyLine(
        locations=bbox,
        color="red",
        weight=3
    ).add_to(m)

    # Display map
    st_folium(m, width=1200, height=500)

    # 🔹 ROW 4 → Q&A
    st.subheader("💬 Ask Research Question")

    question = st.text_input("Enter your question")

    if st.button("Get Answer"):
        if question.strip() != "":
            with st.spinner("Thinking..."):
                answer = generate_answer(
                    data["scene"],
                    st.session_state["location"],
                    question
                )

            st.success(f"""
**Question:** {question}

**Answer:** {answer}
""")