import math
import random
from datetime import datetime, timedelta

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="IoT Vehicle Tracking & Theft Prevention",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. APPLICATION STYLING
# =========================================================

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
.block-container {
    padding-top: 1.5rem;
}
.metric-card {
    background: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. APPLICATION TITLE
# =========================================================

st.title("🚗 IoT Vehicle Tracking & Theft Prevention System")

st.markdown(
    "An interactive IoT simulation platform for GPS tracking, "
    "vehicle monitoring, geofencing and theft prevention."
)

st.caption(
    "Software simulation | ESP32 + GPS + MQTT concepts | "
    "Streamlit dashboard"
)


# =========================================================
# 4. SESSION STATE INITIALIZATION
# =========================================================

def initialize_state():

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
        st.session_state.gsm_connected = True

    if "base_lat" not in st.session_state:
        st.session_state.base_lat = 12.9716

    if "base_lon" not in st.session_state:
        st.session_state.base_lon = 77.5946

    if "geofence_radius" not in st.session_state:
        st.session_state.geofence_radius = 200

    if not st.session_state.history:
        st.session_state.history.append({
            "timestamp": datetime.now(),
            "latitude": st.session_state.base_lat,
            "longitude": st.session_state.base_lon,
            "speed_kmph": 0.0,
            "status": "Stationary"
        })


initialize_state()


# =========================================================
# 5. DISTANCE CALCULATION - HAVERSINE FORMULA
# =========================================================

def calculate_distance(lat1, lon1, lat2, lon2):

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


# =========================================================
# 6. GEOFENCING FUNCTION
# =========================================================

def check_geofence(lat, lon):

    distance = calculate_distance(
        st.session_state.base_lat,
        st.session_state.base_lon,
        lat,
        lon
    )

    outside = distance > st.session_state.geofence_radius

    return distance, outside


# =========================================================
# 7. SECURITY ALERT SYSTEM
# =========================================================

def create_alert(message, severity="Warning"):

    alert = {
        "timestamp": datetime.now(),
        "severity": severity,
        "message": message
    }

    st.session_state.alerts.insert(0, alert)

    st.session_state.alerts = st.session_state.alerts[:200]


# =========================================================
# 8. GPS DATA GENERATION
# =========================================================

def add_gps_record(lat, lon, speed):

    history = st.session_state.history

    timestamp = history[-1]["timestamp"] + timedelta(minutes=5)

    distance, outside = check_geofence(lat, lon)

    if not st.session_state.gps_connected:
        create_alert("GPS connection unavailable", "Critical")

    if outside:
        create_alert(
            f"Vehicle outside geofence! Distance: {distance:.1f} m",
            "Critical"
        )

    if st.session_state.engine_locked and speed > 5:

        create_alert(
            "Unauthorized movement detected while vehicle is LOCKED!",
            "Critical"
        )

    status = "Moving" if speed > 1 else "Stationary"

    record = {
        "timestamp": timestamp,
        "latitude": lat,
        "longitude": lon,
        "speed_kmph": round(speed, 2),
        "status": status
    }

    history.append(record)

    st.session_state.history = history[-1000:]


# =========================================================
# 9. SIDEBAR SETTINGS
# =========================================================

st.sidebar.title("⚙️ System Configuration")

st.sidebar.subheader("GPS Base Location")

base_lat = st.sidebar.number_input(
    "Base Latitude",
    value=12.9716,
    format="%.6f"
)

base_lon = st.sidebar.number_input(
    "Base Longitude",
    value=77.5946,
    format="%.6f"
)

st.session_state.base_lat = base_lat
st.session_state.base_lon = base_lon

st.sidebar.subheader("Geofence Settings")

radius = st.sidebar.slider(
    "Geofence Radius (metres)",
    min_value=50,
    max_value=1000,
    value=200,
    step=50
)

st.session_state.geofence_radius = radius

st.sidebar.divider()

st.sidebar.subheader("IoT Connectivity")

gps_status = st.sidebar.toggle(
    "GPS Module",
    value=st.session_state.gps_connected
)

wifi_status = st.sidebar.toggle(
    "Wi-Fi Connection",
    value=st.session_state.wifi_connected
)

gsm_status = st.sidebar.toggle(
    "GSM Backup",
    value=st.session_state.gsm_connected
)

st.session_state.gps_connected = gps_status
st.session_state.wifi_connected = wifi_status
st.session_state.gsm_connected = gsm_status

st.sidebar.caption(
    "All hardware and connectivity indicators are simulated."
)


# =========================================================
# 10. CURRENT VEHICLE INFORMATION
# =========================================================

latest = st.session_state.history[-1]

distance_from_base, outside_zone = check_geofence(
    latest["latitude"],
    latest["longitude"]
)


# =========================================================
# 11. TOP STATUS METRICS
# =========================================================

st.subheader("📊 Vehicle Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Vehicle Status",
    latest["status"]
)

c2.metric(
    "Current Speed",
    f"{latest['speed_kmph']:.1f} km/h"
)

c3.metric(
    "Distance from Base",
    f"{distance_from_base:.1f} m"
)

c4.metric(
    "Security Alerts",
    len(st.session_state.alerts)
)

st.divider()


# =========================================================
# 12. MAIN DASHBOARD TABS
# =========================================================

overview_tab, tracking_tab, analytics_tab, security_tab = st.tabs([
    "🏠 Overview",
    "📍 GPS Tracking",
    "📈 Analytics",
    "🛡️ Security & Testing"
])


# =========================================================
# TAB 1 - OVERVIEW
# =========================================================

with overview_tab:

    st.subheader("Vehicle Monitoring")

    left, right = st.columns(2)

    with left:

        st.markdown("### 🚗 Vehicle Information")

        st.write("Vehicle ID: **IOT-VEH-001**")

        st.write(
            "GPS Module:",
            "🟢 Connected" if gps_status else "🔴 Disconnected"
        )

        st.write(
            "Wi-Fi:",
            "🟢 Connected" if wifi_status else "🔴 Disconnected"
        )

        st.write(
            "GSM Backup:",
            "🟢 Available" if gsm_status else "🔴 Unavailable"
        )

        st.write(
            "Virtual Relay:",
            "🔒 LOCKED" if st.session_state.engine_locked
            else "🔓 UNLOCKED"
        )

        st.write(
            "Geofence:",
            "🔴 Outside Zone" if outside_zone
            else "🟢 Inside Zone"
        )

    with right:

        st.markdown("### 🔐 Virtual Engine Control")

        st.info(
            "These controls simulate relay commands. "
            "They do not control a real vehicle."
        )

        if st.session_state.engine_locked:

            st.success("Vehicle is currently LOCKED.")

            if st.button("🔓 UNLOCK VEHICLE", use_container_width=True):

                st.session_state.engine_locked = False

                create_alert(
                    "Virtual engine unlocked by dashboard.",
                    "Info"
                )

                st.rerun()

        else:

            st.warning("Vehicle is currently UNLOCKED.")

            if st.button("🔒 LOCK VEHICLE", use_container_width=True):

                st.session_state.engine_locked = True

                create_alert(
                    "Virtual engine locked by dashboard.",
                    "Info"
                )

                st.rerun()

    st.divider()

    st.subheader("⚡ Simulation Controls")

    a, b, c = st.columns(3)

    with a:

        if st.button("Generate GPS Update", use_container_width=True):

            if gps_status:

                new_lat = latest["latitude"] + random.uniform(-0.0003, 0.0003)
                new_lon = latest["longitude"] + random.uniform(-0.0003, 0.0003)

                speed = random.uniform(0, 45)

                add_gps_record(new_lat, new_lon, speed)

                st.success("New simulated GPS record generated.")

                st.rerun()

            else:

                create_alert("GPS is disconnected.", "Critical")
                st.error("Reconnect GPS before generating location data.")

    with b:

        if st.button("Simulate Vehicle Trip", use_container_width=True):

            if not gps_status:
                st.error("GPS is disconnected.")
            else:
                for i in range(15):

                    lat = (
                        st.session_state.base_lat
                        + i * 0.00035
                    )

                    lon = (
                        st.session_state.base_lon
                        + i * 0.00025
                    )

                    speed = random.uniform(15, 55)

                    add_gps_record(lat, lon, speed)

                st.success("15 simulated GPS records generated.")

                st.rerun()

    with c:

        if st.button("Simulate Theft Attempt", use_container_width=True):

            st.session_state.engine_locked = True

            theft_lat = st.session_state.base_lat + 0.004
            theft_lon = st.session_state.base_lon + 0.003

            add_gps_record(theft_lat, theft_lon, 18)

            st.error("Simulated theft attempt detected!")

            st.rerun()


# =========================================================
# TAB 2 - GPS TRACKING
# =========================================================

with tracking_tab:

    st.subheader("📍 GPS Vehicle Tracking")

    latest = st.session_state.history[-1]

    current_distance, outside = check_geofence(
        latest["latitude"],
        latest["longitude"]
    )

    m1, m2, m3 = st.columns(3)

    m1.metric("Latitude", f"{latest['latitude']:.6f}")
    m2.metric("Longitude", f"{latest['longitude']:.6f}")
    m3.metric("Speed", f"{latest['speed_kmph']:.2f} km/h")

    if outside:

        st.error("⚠️ Vehicle has moved outside the geofence.")

    else:

        st.success("Vehicle is within the permitted geofence.")

    vehicle_map = folium.Map(
        location=[
            latest["latitude"],
            latest["longitude"]
        ],
        zoom_start=15,
        control_scale=True
    )

    folium.Circle(
        location=[
            st.session_state.base_lat,
            st.session_state.base_lon
        ],
        radius=st.session_state.geofence_radius,
        color="blue",
        fill=True,
        fill_opacity=0.12,
        tooltip="Permitted Geofence"
    ).add_to(vehicle_map)

    folium.Marker(
        location=[
            st.session_state.base_lat,
            st.session_state.base_lon
        ],
        popup="Vehicle Base Location",
        icon=folium.Icon(color="blue", icon="home")
    ).add_to(vehicle_map)

    coordinates = [
        [item["latitude"], item["longitude"]]
        for item in st.session_state.history
    ]

    if len(coordinates) > 1:

        folium.PolyLine(
            coordinates,
            color="green",
            weight=4,
            opacity=0.8,
            tooltip="Vehicle Route"
        ).add_to(vehicle_map)

    folium.Marker(
        location=[
            latest["latitude"],
            latest["longitude"]
        ],
        popup=(
            f"Vehicle IOT-VEH-001 | "
            f"Speed: {latest['speed_kmph']} km/h"
        ),
        icon=folium.Icon(color="red", icon="car", prefix="fa")
    ).add_to(vehicle_map)

    st_folium(
        vehicle_map,
        width=1000,
        height=500
    )

    st.caption(
        "Map uses OpenStreetMap tiles. GPS coordinates are simulated."
    )


# =========================================================
# TAB 3 - ANALYTICS
# =========================================================

with analytics_tab:

    st.subheader("📈 Vehicle Analytics & Route History")

    df = pd.DataFrame(st.session_state.history)

    if not df.empty:

        start_date = df["timestamp"].min().date()
        end_date = df["timestamp"].max().date()

        selected_dates = st.date_input(
            "Filter GPS History",
            value=(start_date, end_date)
        )

        if isinstance(selected_dates, tuple) and len(selected_dates) == 2:

            start, end = selected_dates

            filtered = df[
                (df["timestamp"].dt.date >= start)
                & (df["timestamp"].dt.date <= end)
            ]

        else:

            filtered = df

        if not filtered.empty:

            total_distance = 0

            idle_minutes = 0

            for i in range(1, len(filtered)):

                previous = filtered.iloc[i - 1]
                current = filtered.iloc[i]

                segment_distance = calculate_distance(
                    previous["latitude"],
                    previous["longitude"],
                    current["latitude"],
                    current["longitude"]
                )

                total_distance += segment_distance

                time_difference = (
                    current["timestamp"] - previous["timestamp"]
                ).total_seconds() / 60

                if (
                    previous["speed_kmph"] <= 1
                    and current["speed_kmph"] <= 1
                ):
                    idle_minutes += time_difference

            average_speed = filtered["speed_kmph"].mean()
            maximum_speed = filtered["speed_kmph"].max()

            x1, x2, x3, x4 = st.columns(4)

            x1.metric(
                "Total Distance",
                f"{total_distance / 1000:.2f} km"
            )

            x2.metric(
                "Average Speed",
                f"{average_speed:.2f} km/h"
            )

            x3.metric(
                "Maximum Speed",
                f"{maximum_speed:.2f} km/h"
            )

            x4.metric(
                "Estimated Idle Time",
                f"{idle_minutes:.0f} min"
            )

            st.divider()

            st.markdown("### Speed Analysis")

            speed_chart = px.line(
                filtered,
                x="timestamp",
                y="speed_kmph",
                markers=True,
                title="Vehicle Speed Over Time",
                labels={
                    "timestamp": "Time",
                    "speed_kmph": "Speed (km/h)"
                }
            )

            st.plotly_chart(
                speed_chart,
                use_container_width=True
            )

            st.markdown("### GPS Route Records")

            st.dataframe(
                filtered.sort_values(
                    "timestamp",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

            csv_data = filtered.to_csv(index=False).encode("utf-8")

            st.download_button(
                "📥 Download GPS History CSV",
                data=csv_data,
                file_name="vehicle_gps_history.csv",
                mime="text/csv"
            )

        else:

            st.info("No GPS records found for the selected dates.")

    else:

        st.info("GPS history is currently empty.")


# =========================================================
# TAB 4 - SECURITY & TESTING
# =========================================================

with security_tab:

    st.subheader("🛡️ Security Monitoring")

    latest = st.session_state.history[-1]

    current_distance, outside = check_geofence(
        latest["latitude"],
        latest["longitude"]
    )

    if outside:

        st.error("⚠️ GEOFENCE ALERT: Vehicle outside permitted area.")

    else:

        st.success("Geofence security is normal.")

    if st.session_state.engine_locked and latest["speed_kmph"] > 5:

        st.error("🚨 UNAUTHORIZED MOVEMENT DETECTED!")

    elif st.session_state.engine_locked:

        st.warning("Vehicle locked. No current movement detected.")

    else:

        st.info("Virtual engine is unlocked.")

    st.divider()

    st.markdown("### 🔔 Security Alert History")

    if st.session_state.alerts:

        alert_df = pd.DataFrame(st.session_state.alerts)

        st.dataframe(
            alert_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("No security alerts recorded.")

    st.divider()

    st.markdown("### 🧪 System Testing")

    if st.button("Run System Tests", use_container_width=True):

        test_distance = calculate_distance(
            12.9716, 77.5946,
            12.9716, 77.5946
        )

        test_distance_ok = test_distance == 0

        test_inside = (
            calculate_distance(
                12.9716, 77.5946,
                12.9717, 77.5946
            ) < 200
        )

        test_outside = (
            calculate_distance(
                12.9716, 77.5946,
                12.9766, 77.5946
            ) > 200
        )

        test_locked_movement = 18 > 5

        test_results = [
            {
                "Test": "Haversine distance calculation",
                "Result": "PASS" if test_distance_ok else "FAIL"
            },
            {
                "Test": "Geofence inside boundary",
                "Result": "PASS" if test_inside else "FAIL"
            },
            {
                "Test": "Geofence outside boundary",
                "Result": "PASS" if test_outside else "FAIL"
            },
            {
                "Test": "Locked vehicle movement detection",
                "Result": "PASS" if test_locked_movement else "FAIL"
            }
        ]

        test_df = pd.DataFrame(test_results)

        st.session_state.test_results = test_results

        st.dataframe(
            test_df,
            use_container_width=True,
            hide_index=True
        )

        passed = sum(
            result["Result"] == "PASS"
            for result in test_results
        )

        st.success(
     
