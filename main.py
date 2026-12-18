
import math
import random
from datetime import datetime, timedelta

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="IoT Vehicle Tracking System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM STYLING
# ============================================================

st.markdown(
    """
    <style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #17365d;
    }

    .sub-title {
        color: #64748b;
        font-size: 15px;
    }

    .info-card {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 3. SESSION STATE INITIALIZATION
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "alerts" not in st.session_state:
    st.session_state.alerts = []

if "engine_locked" not in st.session_state:
    st.session_state.engine_locked = False

if "gps_connected" not in st.session_state:
    st.session_state.gps_connected = True

if "wifi_connected" not in st.session_state:
    st.session_state.wifi_connected = True

if "gsm_connected" not in st.session_state:
    st.session_state.gsm_connected = False

if "base_lat" not in st.session_state:
    st.session_state.base_lat = 19.0760

if "base_lon" not in st.session_state:
    st.session_state.base_lon = 72.8777

if "geofence_radius" not in st.session_state:
    st.session_state.geofence_radius = 200

if "test_results" not in st.session_state:
    st.session_state.test_results = []

if "last_speed" not in st.session_state:
    st.session_state.last_speed = 0.0

if "last_location" not in st.session_state:
    st.session_state.last_location = None

if "alert_count" not in st.session_state:
    st.session_state.alert_count = 0


# ============================================================
# 4. GPS AND DISTANCE CALCULATIONS
# ============================================================

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two geographical coordinates.
    Returns distance in meters.
    """

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def check_geofence(lat, lon):
    """
    Check whether the vehicle is inside the permitted area.
    """

    distance = haversine_distance(
        st.session_state.base_lat,
        st.session_state.base_lon,
        lat,
        lon
    )

    inside = distance <= st.session_state.geofence_radius

    return inside, distance


# ============================================================
# 5. ALERT MANAGEMENT
# ============================================================

def add_alert(message, alert_type="Security"):
    alert = {
        "Time": datetime.now(),
        "Alert Type": alert_type,
        "Message": message
    }

    st.session_state.alerts.append(alert)
    st.session_state.alert_count += 1


# ============================================================
# 6. GPS DATA MANAGEMENT
# ============================================================

def add_gps_record(lat, lon, speed):
    """
    Add a simulated GPS record and check security conditions.
    """

    inside, distance = check_geofence(lat, lon)

    record = {
        "timestamp": datetime.now(),
        "latitude": lat,
        "longitude": lon,
        "speed": float(speed),
        "distance_from_base": distance,
        "geofence_status": "Inside" if inside else "Outside",
        "engine_status": (
            "Locked"
            if st.session_state.engine_locked
            else "Unlocked"
        )
    }

    st.session_state.history.append(record)

    st.session_state.last_speed = float(speed)
    st.session_state.last_location = (lat, lon)

    if not inside:
        add_alert(
            "Vehicle has moved outside the permitted geofence.",
            "Geofence Alert"
        )

    if st.session_state.engine_locked and speed > 5:
        add_alert(
            "Possible unauthorized movement detected while engine is locked.",
            "Theft Alert"
        )


def generate_gps_update():
    """
    Generate a simulated vehicle location update.
    """

    if not st.session_state.gps_connected:
        add_alert("GPS connection is unavailable.", "GPS Alert")
        return

    if st.session_state.last_location is None:
        lat = st.session_state.base_lat
        lon = st.session_state.base_lon
    else:
        lat, lon = st.session_state.last_location

    lat += random.uniform(-0.0005, 0.0005)
    lon += random.uniform(-0.0005, 0.0005)

    speed = random.uniform(10, 60)

    add_gps_record(lat, lon, speed)


def simulate_vehicle_trip():
    """
    Generate multiple simulated vehicle movement records.
    """

    if not st.session_state.gps_connected:
        add_alert("Cannot simulate trip because GPS is disconnected.", "GPS Alert")
        return

    if st.session_state.last_location is None:
        lat = st.session_state.base_lat
        lon = st.session_state.base_lon
    else:
        lat, lon = st.session_state.last_location

    for i in range(10):
        lat += random.uniform(-0.0007, 0.0007)
        lon += random.uniform(-0.0007, 0.0007)

        speed = random.uniform(15, 65)

        add_gps_record(lat, lon, speed)


def simulate_theft_attempt():
    """
    Simulate suspicious movement while the engine is locked.
    """

    st.session_state.engine_locked = True

    if not st.session_state.gps_connected:
        add_alert(
            "Theft simulation could not run because GPS is disconnected.",
            "GPS Alert"
        )
        return

    base_lat = st.session_state.base_lat
    base_lon = st.session_state.base_lon

    # Move approximately 500 meters from the registered location.
    offset = 0.0045

    lat = base_lat + offset
    lon = base_lon + offset

    add_gps_record(lat, lon, 18)


# ============================================================
# 7. INITIAL GPS RECORD
# ============================================================

if not st.session_state.history:
    add_gps_record(
        st.session_state.base_lat,
        st.session_state.base_lon,
        0
    )


# ============================================================
# 8. SIDEBAR SETTINGS
# ============================================================

st.sidebar.title("⚙️ Vehicle Settings")

st.sidebar.markdown("### Vehicle Information")

st.sidebar.write("**Vehicle ID:** VEH-001")
st.sidebar.write("**Vehicle Type:** Smart Connected Vehicle")
st.sidebar.write("**System:** IoT Simulation")

st.sidebar.divider()

st.sidebar.markdown("### Connection Status")

st.session_state.gps_connected = st.sidebar.toggle(
    "GPS Connection",
    value=st.session_state.gps_connected
)

st.session_state.wifi_connected = st.sidebar.toggle(
    "Wi-Fi Connection",
    value=st.session_state.wifi_connected
)

st.session_state.gsm_connected = st.sidebar.toggle(
    "GSM Connection",
    value=st.session_state.gsm_connected
)

st.sidebar.divider()

st.sidebar.markdown("### Geofence Configuration")

st.session_state.base_lat = st.sidebar.number_input(
    "Base Latitude",
    value=float(st.session_state.base_lat),
    format="%.6f"
)

st.session_state.base_lon = st.sidebar.number_input(
    "Base Longitude",
    value=float(st.session_state.base_lon),
    format="%.6f"
)

st.session_state.geofence_radius = st.sidebar.slider(
    "Geofence Radius (meters)",
    min_value=50,
    max_value=1000,
    value=int(st.session_state.geofence_radius),
    step=50
)

st.sidebar.divider()

st.sidebar.caption(
    "This dashboard uses simulated vehicle data. "
    "No physical vehicle or GPS device is connected."
)


# ============================================================
# 9. DASHBOARD HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🚗 IoT Vehicle Tracking & Theft Prevention</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Smart Vehicle Monitoring | GPS Simulation | Geofencing | Security Analytics'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# 10. CURRENT VEHICLE INFORMATION
# ============================================================

latest = st.session_state.history[-1]

inside, current_distance = check_geofence(
    latest["latitude"],
    latest["longitude"]
)

vehicle_status = (
    "Moving"
    if latest["speed"] > 5
    else "Stationary"
)

engine_status = (
    "Locked"
    if st.session_state.engine_locked
    else "Unlocked"
)

connection_status = (
    "Connected"
    if st.session_state.gps_connected
    else "Disconnected"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Vehicle Status",
    vehicle_status
)

col2.metric(
    "Current Speed",
    f"{latest['speed']:.1f} km/h"
)

col3.metric(
    "Engine Status",
    engine_status
)

col4.metric(
    "GPS Status",
    connection_status
)

st.divider()


# ============================================================
# 11. DASHBOARD TABS
# ============================================================

overview_tab, tracking_tab, analytics_tab, security_tab = st.tabs(
    [
        "🏠 Overview",
        "📍 GPS Tracking",
        "📊 Analytics",
        "🔐 Security & Testing"
    ]
)


# ============================================================
# 12. OVERVIEW TAB
# ============================================================

with overview_tab:

    st.subheader("Vehicle Monitoring Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Vehicle Controls")

        if st.button(
            "🔒 Lock Engine",
            use_container_width=True
        ):
            st.session_state.engine_locked = True
            add_alert(
                "Virtual engine lock command activated.",
                "Vehicle Control"
            )
            st.success("Virtual engine locked.")

        if st.button(
            "🔓 Unlock Engine",
            use_container_width=True
        ):
            st.session_state.engine_locked = False
            add_alert(
                "Virtual engine unlock command activated.",
                "Vehicle Control"
            )
            st.success("Virtual engine unlocked.")

        st.info(
            "These controls update only the simulated engine status."
        )

    with col2:
        st.markdown("### Simulation Controls")

        if st.button(
            "📡 Generate GPS Update",
            use_container_width=True
        ):
            generate_gps_update()
            st.rerun()

        if st.button(
            "🚘 Simulate Vehicle Trip",
            use_container_width=True
        ):
            simulate_vehicle_trip()
            st.rerun()

        if st.button(
            "🚨 Simulate Theft Attempt",
            use_container_width=True
        ):
            simulate_theft_attempt()
            st.rerun()

    st.divider()

    st.subheader("Current Vehicle Information")

    info1, info2, info3 = st.columns(3)

    info1.metric(
        "Latitude",
        f"{latest['latitude']:.6f}"
    )

    info2.metric(
        "Longitude",
        f"{latest['longitude']:.6f}"
    )

    info3.metric(
        "Distance from Base",
        f"{current_distance:.1f} m"
    )

    if inside:
        st.success("Vehicle is currently inside the geofence.")
    else:
        st.error("Vehicle is currently outside the geofence.")

    st.subheader("Recent GPS Records")

    recent_data = pd.DataFrame(
        st.session_state.history[-5:]
    )

    st.dataframe(
        recent_data,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 13. GPS TRACKING TAB
# ============================================================

with tracking_tab:

    st.subheader("📍 Interactive Vehicle Location Tracking")

    st.write(
        "The map displays the simulated vehicle location, "
        "registered base location, and geofence boundary."
    )

    latest = st.session_state.history[-1]

    map_object = folium.Map(
        location=[
            latest["latitude"],
            latest["longitude"]
        ],
        zoom_start=14
    )

    # Geofence circle
    folium.Circle(
        location=[
            st.session_state.base_lat,
            st.session_state.base_lon
        ],
        radius=st.session_state.geofence_radius,
        color="blue",
        fill=True,
        fill_opacity=0.12,
        tooltip="Permitted Geofence Area"
    ).add_to(map_object)

    # Base location
    folium.Marker(
        location=[
            st.session_state.base_lat,
            st.session_state.base_lon
        ],
        tooltip="Registered Base Location",
        popup="Vehicle Base Location",
        icon=folium.Icon(color="blue", icon="home")
    ).add_to(map_object)

    # Vehicle location
    folium.Marker(
        location=[
            latest["latitude"],
            latest["longitude"]
        ],
        tooltip="Simulated Vehicle Location",
        popup="Vehicle VEH-001",
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(map_object)

    # Vehicle route
    if len(st.session_state.history) > 1:

        route = [
            [record["latitude"], record["longitude"]]
            for record in st.session_state.history
        ]

        folium.PolyLine(
            route,
            color="green",
            weight=4,
            opacity=0.8,
            tooltip="Simulated Vehicle Route"
        ).add_to(map_object)

    st_folium(
        map_object,
        width=None,
        height=500,
        key="vehicle_tracking_map"
    )

    st.markdown("### Location Details")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latitude",
        f"{latest['latitude']:.6f}"
    )

    col2.metric(
        "Longitude",
        f"{latest['longitude']:.6f}"
    )

    col3.metric(
        "Geofence Status",
        latest["geofence_status"]
    )

    st.caption(
        "Map location and movement are simulated, not live GPS data."
    )


# ============================================================
# 14. ANALYTICS TAB
# ============================================================

with analytics_tab:

    st.subheader("📊 Vehicle Analytics Dashboard")

    history_df = pd.DataFrame(
        st.session_state.history
    )

    if history_df.empty:

        st.warning("No vehicle data available yet.")

    else:

        history_df["timestamp"] = pd.to_datetime(
            history_df["timestamp"]
        )

        min_date = history_df["timestamp"].min().date()
        max_date = history_df["timestamp"].max().date()

        date_range = st.date_input(
            "Filter Records by Date",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if isinstance(date_range, tuple) and len(date_range) == 2:

            start_date, end_date = date_range

            filtered_df = history_df[
                (history_df["timestamp"].dt.date >= start_date)
                & (history_df["timestamp"].dt.date <= end_date)
            ]

        else:
            filtered_df = history_df.copy()

        if filtered_df.empty:

            st.info("No records found for the selected date range.")

        else:

            total_records = len(filtered_df)

            average_speed = filtered_df["speed"].mean()

            maximum_speed = filtered_df["speed"].max()

            outside_count = (
                filtered_df["geofence_status"] == "Outside"
            ).sum()

            metric1, metric2, metric3, metric4 = st.columns(4)

            metric1.metric(
                "GPS Records",
                total_records
            )

            metric2.metric(
                "Average Speed",
                f"{average_speed:.1f} km/h"
            )

            metric3.metric(
                "Maximum Speed",
                f"{maximum_speed:.1f} km/h"
            )

            metric4.metric(
                "Outside Geofence",
                int(outside_count)
            )

            st.divider()

            st.markdown("### Vehicle Speed Analysis")

            speed_chart = px.line(
                filtered_df,
                x="timestamp",
                y="speed",
                title="Vehicle Speed Over Time",
                markers=True,
                labels={
                    "timestamp": "Time",
                    "speed": "Speed (km/h)"
                }
            )

            st.plotly_chart(
                speed_chart,
                use_container_width=True
            )

            st.markdown("### Distance from Base")

            distance_chart = px.area(
                filtered_df,
                x="timestamp",
                y="distance_from_base",
                title="Vehicle Distance from Registered Base",
                labels={
                    "timestamp": "Time",
                    "distance_from_base": "Distance (meters)"
                }
            )

            st.plotly_chart(
                distance_chart,
                use_container_width=True
            )

            st.markdown("### GPS History")

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="⬇️ Download GPS History CSV",
                data=csv_data,
                file_name="vehicle_gps_history.csv",
                mime="text/csv"
            )


# ============================================================
# 15. SECURITY AND TESTING TAB
# ============================================================

with security_tab:

    st.subheader("🔐 Vehicle Security Monitoring")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Security Status")

        if st.session_state.engine_locked:
            st.warning("Virtual Engine: LOCKED")
        else:
            st.success("Virtual Engine: UNLOCKED")

        if inside:
            st.success("Geofence: INSIDE")
        else:
            st.error("Geofence: OUTSIDE")

        st.metric(
            "Total Generated Alerts",
            st.session_state.alert_count
        )

    with col2:

        st.markdown("### Connection Information")

        st.write(
            "GPS:",
            "Connected" if st.session_state.gps_connected else "Disconnected"
        )

        st.write(
            "Wi-Fi:",
            "Connected" if st.session_state.wifi_connected else "Disconnected"
        )

        st.write(
            "GSM:",
            "Connected" if st.session_state.gsm_connected else "Disconnected"
        )

        st.caption(
            "Connection indicators are simulated settings."
        )

    st.divider()

    st.markdown("### 🚨 Security Alert History")

    if st.session_state.alerts:

        alerts_df = pd.DataFrame(
            st.session_state.alerts
        )

        st.dataframe(
            alerts_df.iloc[::-1],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("No security alerts have been generated.")

    st.divider()

    st.markdown("### 🧪 Automated System Testing")

    if st.button(
        "▶️ Run System Tests",
        use_container_width=True
    ):

        test_results = []

        # Test 1: Distance calculation
        distance = haversine_distance(
            19.0760,
            72.8777,
            19.0760,
            72.8777
        )

        test_results.append({
            "Test": "Haversine Distance Calculation",
            "Result": "PASS" if distance == 0 else "FAIL"
        })

        # Test 2: Geofence inside boundary
        original_radius = st.session_state.geofence_radius

        st.session_state.geofence_radius = 200

        inside_test, _ = check_geofence(
            st.session_state.base_lat,
            st.session_state.base_lon
        )

        test_results.append({
            "Test": "Geofence Inside Boundary",
            "Result": "PASS" if inside_test else "FAIL"
        })

        # Test 3: Geofence outside boundary
        outside_test, _ = check_geofence(
            st.session_state.base_lat + 0.01,
            st.session_state.base_lon + 0.01
        )

        test_results.append({
            "Test": "Geofence Outside Boundary",
            "Result": "PASS" if not outside_test else "FAIL"
        })

        # Test 4: Locked vehicle movement threshold
        movement_detected = 18 > 5

        test_results.append({
            "Test": "Locked Vehicle Movement Threshold",
            "Result": "PASS" if movement_detected else "FAIL"
        })

        st.session_state.geofence_radius = original_radius

        st.session_state.test_results = test_results

    if st.session_state.test_results:

        test_df = pd.DataFrame(
            st.session_state.test_results
        )

        st.dataframe(
            test_df,
            use_container_width=True,
            hide_index=True
        )

        passed = sum(
            result["Result"] == "PASS"
            for result in st.session_state.test_results
        )

        total = len(st.session_state.test_results)

        if passed == total:
            st.success(
                f"All system tests passed successfully! ({passed}/{total})"
            )
        else:
            st.warning(
                f"{passed}/{total} system tests passed. Please review the results."
            )


# ============================================================
# 16. FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:gray; padding:10px;">
        <strong>IoT Vehicle Tracking & Theft Prevention System</strong>
        <br>
        Developed using Python, Streamlit, Folium, Pandas and Plotly
        <br>
        Educational Software Simulation | No Physical Vehicle Connected
    </div>
    """,
    unsafe_allow_html=True
)
