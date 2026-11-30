import streamlit as st
import streamlit.components.v1 as components
import requests
import pandas as pd
import matplotlib.pyplot as plt

from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Buea Weather Intelligence",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CONFIGURATION
# =====================================================
LATITUDE = 4.15
LONGITUDE = 9.24
TIMEZONE = "Africa/Douala"
HISTORY_FILE = Path("Buea_weather_history.csv")
API_URL = "https://api.open-meteo.com/v1/forecast"



# =====================================================
# PROFESSIONAL UI STYLING
# =====================================================
st.markdown("""\n<style>ody, [data-testid="stAppViewContainer"] { background: #f4f7fb; }
[data-testid="stHeader"] { background: rgba(255,255,255,0); }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #102b46 0%, #173d61 100%); }
[data-testid="stSidebar"] * { color: #f5f8fc !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding: 7px 4px; }
.block-container { padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1500px; }
.dashboard-header { background: linear-gradient(120deg, #102b46, #1d527e); padding: 25px 28px; border-radius: 18px; color: white; margin-bottom: 18px; }
.dashboard-header h1 { margin: 0; color: white; font-size: 30px; font-weight: 750; letter-spacing: .2px; }
.dashboard-header p { margin: 7px 0 0 0; color: #d7e8f5; font-size: 14px; }
.section-heading { color: #163a5a; font-weight: 700; font-size: 21px; margin: 5px 0 8px 0; }
.section-caption { color: #718096; font-size: 13px; margin-bottom: 15px; }
[data-testid="stMetric"] { background: white; border: 1px solid #e5ebf2; border-radius: 15px; padding: 17px 18px; box-shadow: 0 4px 14px rgba(22, 50, 79, .045); }
[data-testid="stMetricLabel"] { color: #617386; font-weight: 600; }
[data-testid="stMetricValue"] { color: #153b5c; font-weight: 750; }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { border-radius: 13px; }
div.stButton > button, div.stDownloadButton > button { border-radius: 10px; font-weight: 600; }
hr { border-color: #e2e8f0; }
.footer-note { text-align:center; color:#8291a0; font-size:12px; padding-top:8px; }
@media (max-width: 768px) { .dashboard-header h1 { font-size: 23px; } .block-container { padding-top: 1rem; } }
</style>
""", unsafe_allow_html=True)


# =====================================================
# DATA FETCHING
# =====================================================
@st.cache_data(ttl=900)
def get_weather_data():
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
        "timezone": TIMEZONE,
        "forecast_days": 7
    }
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    result = response.json()
    if "current" not in result or "hourly" not in result or "daily" not in result:
        raise ValueError("The weather API returned incomplete data.")
    return result


# =====================================================
# SIDEBAR / NAVIGATION
# =====================================================
st.sidebar.markdown("## 🌦️ BUEA WEATHER")
st.sidebar.caption("Weather intelligence & analytics")
st.sidebar.divider()
page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Current Weather", "Hourly Forecast", "7-Day Forecast", "Weather History", "Buea Map", "API Information"],
    label_visibility="visible"
)
st.sidebar.divider()
st.sidebar.markdown("**📍 Monitoring Location**")
st.sidebar.write("Buea, South-West Region, Cameroon")
st.sidebar.caption(f"Coordinates: {LATITUDE:.4f}, {LONGITUDE:.4f}")
if st.sidebar.button("↻ Refresh Weather Data", use_container_width=True):
    get_weather_data.clear()
    st.rerun()
st.sidebar.markdown("---")
st.sidebar.caption("Forecast data supplied by Open-Meteo")

# =====================================================
# HEADER
# =====================================================
st.markdown(f"""
<div class="dashboard-header">
    <h1>🌦️ Buea Weather Intelligence</h1>
    <p>Weather monitoring, forecasting and historical climate analytics · Buea, Cameroon</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# LOAD DATA
# =====================================================
with st.spinner("Loading weather information for Buea..."):
    try:
        data = get_weather_data()
        current = data["current"]
        hourly = data["hourly"]
        daily = data["daily"]
        api_connected = True
        api_error = None
    except Exception as error:
        api_connected = False
        api_error = error

if not api_connected:
    st.error(f"Unable to retrieve weather data: {api_error}")
    st.info("Check your internet connection and refresh the dashboard. The map remains available from the Buea Map page.")
    if page == "Buea Map":
        pass
    else:
        st.stop()

# =====================================================
# COMMON DATA (only when API is connected)
# =====================================================
if api_connected:
    temperature = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    rain = current.get("precipitation")
    wind = current.get("wind_speed_10m")
    api_time = current.get("time")
    collection_time = datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d %H:%M:%S")

    hourly_df = pd.DataFrame({
        "Time": hourly["time"],
        "Temperature (°C)": hourly["temperature_2m"],
        "Humidity (%)": hourly["relative_humidity_2m"],
        "Rain Probability (%)": hourly["precipitation_probability"]
    })
    daily_df = pd.DataFrame({
        "Date": daily["time"],
        "Maximum Temperature (°C)": daily["temperature_2m_max"],
        "Minimum Temperature (°C)": daily["temperature_2m_min"],
        "Rainfall (mm)": daily["precipitation_sum"],
        "Rain Probability (%)": daily["precipitation_probability_max"]
    })
    hourly_df["Time"] = pd.to_datetime(hourly_df["Time"])
    daily_df["Date"] = pd.to_datetime(daily_df["Date"])

    # Reusable metric row
    def show_weather_metrics():
        a, b, c, d = st.columns(4)
        a.metric("🌡️ Temperature", f"{temperature} °C" if temperature is not None else "N/A")
        b.metric("💧 Relative Humidity", f"{humidity} %" if humidity is not None else "N/A")
        c.metric("🌧️ Rainfall", f"{rain} mm" if rain is not None else "N/A")
        d.metric("💨 Wind Speed", f"{wind} km/h" if wind is not None else "N/A")

# =====================================================
# MAP EMBED
# =====================================================
def show_buea_map(height=470):
    map_url = "https://www.google.com/maps?q= Buea,Cameroon&z=13&output=embed".replace(" ", "")
    components.iframe(map_url, height=height, scrolling=True)
    st.caption("Map centered on Buea, Cameroon. Use the map controls to zoom, pan, or open Google Maps.")
    st.link_button("Open Buea in Google Maps", "https://www.google.com/maps/search/?api=1&query=Buea%2C+Cameroon")

# =====================================================
# OVERVIEW PAGE
# =====================================================
if page == "Overview":
    st.markdown('<div class="section-heading">Weather at a Glance</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Current model conditions and a quick look at the week ahead.</div>', unsafe_allow_html=True)
    show_weather_metrics()
    st.caption(f"Model timestamp: {api_time} · Dashboard retrieved: {collection_time} · Local time zone: Africa/Douala")
    st.divider()

    left, right = st.columns([1.25, 1])
    with left:
        st.markdown('<div class="section-heading">Next 24 Hours · Temperature</div>', unsafe_allow_html=True)
        next_24 = hourly_df.head(24)
        fig, ax = plt.subplots(figsize=(9, 3.5))
        ax.plot(next_24["Time"], next_24["Temperature (°C)"], marker="o", linewidth=2)
        ax.set_ylabel("°C")
        ax.grid(True, alpha=.25)
        ax.tick_params(axis="x", rotation=35)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with right:
        st.markdown('<div class="section-heading">Rain Probability · 24 Hours</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(8, 3.5))
        ax.bar(next_24["Time"], next_24["Rain Probability (%)"])
        ax.set_ylabel("Probability (%)")
        ax.set_ylim(0, 100)
        ax.grid(axis="y", alpha=.25)
        ax.tick_params(axis="x", rotation=35)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.divider()
    st.markdown('<div class="section-heading">7-Day Forecast Summary</div>', unsafe_allow_html=True)
    forecast_cols = st.columns(7)
    for index, row in daily_df.iterrows():
        with forecast_cols[index]:
            st.markdown(f"**{row['Date'].strftime('%a')}**")
            st.metric("High", f"{row['Maximum Temperature (°C)']:.1f}°")
            st.caption(f"Low: {row['Minimum Temperature (°C)']:.1f}°")
            st.caption(f"🌧️ {row['Rain Probability (%)']:.0f}%")
    st.divider()
    st.markdown('<div class="section-heading">Buea Geographic Location</div>', unsafe_allow_html=True)
    show_buea_map(height=400)


# =====================================================
# CURRENT WEATHER PAGE
# =====================================================
elif page == "Current Weather":
    st.markdown('<div class="section-heading">Current Conditions in Buea</div>', unsafe_allow_html=True)
    st.caption(f"Model timestamp: {api_time} · Retrieved: {collection_time}")
    show_weather_metrics()
    st.divider()
    st.markdown('<div class="section-heading">Weather Interpretation</div>', unsafe_allow_html=True)
    if temperature is not None:
        if temperature >= 30:
            st.warning("It is hot in Buea based on the current model temperature.")
        elif temperature >= 20:
            st.success("Temperature is within a moderate range.")
        elif temperature >= 10:
            st.info("The temperature is relatively cool.")
        else:
            st.warning("The reported temperature is unusually low for Buea. Verify the model reading before treating it as a confirmed observation.")
    if rain is not None:
        st.info("Rainfall is being recorded in the current data." if rain > 0 else "No rainfall is recorded in the current data.")
    if humidity is not None and humidity >= 85:
        st.info("Relative humidity is high.")
    st.divider()
    st.markdown('<div class="section-heading">Save Current Weather to History</div>', unsafe_allow_html=True)
    st.write("Saving is manual to prevent duplicate records during dashboard refreshes.")
    if st.button("💾 Save Weather Record", type="primary"):
        new_row = pd.DataFrame([{
            "api_time": api_time,
            "collection_time": collection_time,
            "city": "Buea",
            "temperature": temperature,
            "humidity": humidity,
            "rain": rain,
            "wind": wind
        }])
        if HISTORY_FILE.exists():
            old_df = pd.read_csv(HISTORY_FILE)
            combined_df = pd.concat([old_df, new_row], ignore_index=True)
        else:
            combined_df = new_row
        combined_df = combined_df.drop_duplicates(subset=["api_time", "city"], keep="last")
        combined_df = combined_df.dropna(subset=["temperature"])
        combined_df["city"] = combined_df["city"].str.title()
        combined_df["will_rain"] = combined_df["rain"].apply(lambda x: "Yes" if pd.notna(x) and x > 0 else "No" if pd.notna(x) else "Unknown")
        combined_df["temperature_status"] = combined_df["temperature"].apply(lambda x: "Hot" if x >= 30 else "Moderate" if x >= 20 else "Cool" if x >= 10 else "Unusually Low")
        combined_df.to_csv(HISTORY_FILE, index=False)
        st.success("Weather record saved successfully.")
        st.dataframe(combined_df.tail(10), use_container_width=True, hide_index=True)

# =====================================================
# HOURLY FORECAST
# =====================================================
elif page == "Hourly Forecast":
    st.markdown('<div class="section-heading">Hourly Forecast · Next 24 Hours</div>', unsafe_allow_html=True)
    next_24 = hourly_df.head(24)
    st.dataframe(next_24, use_container_width=True, hide_index=True)
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-heading">Hourly Temperature</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(next_24["Time"], next_24["Temperature (°C)"], marker="o", linewidth=2)
        ax.set_title("Buea Hourly Temperature Forecast")
        ax.set_xlabel("Time")
        ax.set_ylabel("Temperature (°C)")
        ax.grid(True, alpha=.25)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with col2:
        st.markdown('<div class="section-heading">Rain Probability</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(next_24["Time"], next_24["Rain Probability (%)"])
        ax.set_title("Hourly Rain Probability")
        ax.set_xlabel("Time")
        ax.set_ylabel("Probability (%)")
        ax.set_ylim(0, 100)
        ax.grid(axis="y", alpha=.25)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

# =====================================================
# 7-DAY FORECAST
# =====================================================
elif page == "7-Day Forecast":
    st.markdown('<div class="section-heading">7-Day Weather Forecast</div>', unsafe_allow_html=True)
    st.dataframe(daily_df, use_container_width=True, hide_index=True)
    st.divider()
    st.markdown('<div class="section-heading">Maximum and Minimum Temperatures</div>', unsafe_allow_html=True)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(daily_df["Date"], daily_df["Maximum Temperature (°C)"], marker="o", label="Maximum")
    ax.plot(daily_df["Date"], daily_df["Minimum Temperature (°C)"], marker="s", label="Minimum")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True, alpha=.25)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-heading">Rain Probability</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(daily_df["Date"], daily_df["Rain Probability (%)"])
        ax.set_ylabel("Probability (%)")
        ax.set_ylim(0, 100)
        ax.grid(axis="y", alpha=.25)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with col2:
        st.markdown('<div class="section-heading">Expected Rainfall</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(daily_df["Date"], daily_df["Rainfall (mm)"])
        ax.set_ylabel("Rainfall (mm)")
        ax.grid(axis="y", alpha=.25)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    st.download_button("⬇️ Download 7-Day Forecast", daily_df.to_csv(index=False).encode("utf-8"), file_name="Buea_7day_forecast.csv", mime="text/csv")

# =====================================================
# WEATHER HISTORY
# =====================================================
elif page == "Weather History":
    st.markdown('<div class="section-heading">Historical Weather Records</div>', unsafe_allow_html=True)
    if HISTORY_FILE.exists():
        history_df = pd.read_csv(HISTORY_FILE)
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Records", len(history_df))
        if "temperature" in history_df.columns and not history_df["temperature"].dropna().empty:
            col2.metric("Average Temperature", f"{history_df['temperature'].mean():.1f} °C")
            col3.metric("Highest Temperature", f"{history_df['temperature'].max():.1f} °C")
        st.dataframe(history_df, use_container_width=True, hide_index=True)
        if "collection_time" in history_df.columns and "temperature" in history_df.columns:
            st.divider()
            st.markdown('<div class="section-heading">Historical Temperature Trend</div>', unsafe_allow_html=True)
            history_df["collection_time"] = pd.to_datetime(history_df["collection_time"], errors="coerce")
            fig, ax = plt.subplots(figsize=(11, 4.5))
            ax.plot(history_df["collection_time"], history_df["temperature"], marker="o", linewidth=2)
            ax.set_xlabel("Collection Time")
            ax.set_ylabel("Temperature (°C)")
            ax.grid(True, alpha=.25)
            plt.xticks(rotation=40)
            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        st.download_button("⬇️ Download Historical Weather Data", history_df.to_csv(index=False).encode("utf-8"), file_name="Buea_weather_history.csv", mime="text/csv")
    else:
        st.info("No historical records found yet. Go to Current Weather and save your first record.")

# =====================================================
# BUEA MAP
# =====================================================
elif page == "Buea Map":
    st.markdown('<div class="section-heading">Buea Geographic Location</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Explore the city and nearby roads and landmarks on the interactive map.</div>', unsafe_allow_html=True)
    show_buea_map(height=650)
    st.markdown("**Weather monitoring coordinates**")
    c1, c2 = st.columns(2)
    c1.metric("Latitude", f"{LATITUDE:.4f}°")
    c2.metric("Longitude", f"{LONGITUDE:.4f}°")

# =====================================================
# API INFORMATION
# =====================================================
elif page == "API Information":
    st.markdown('<div class="section-heading">Weather API & Data Details</div>', unsafe_allow_html=True)
    st.success("Connected to Open-Meteo successfully.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Latitude", data.get("latitude", LATITUDE))
    c2.metric("Longitude", data.get("longitude", LONGITUDE))
    c3.metric("Timezone", data.get("timezone", TIMEZONE))
    st.markdown("**Units**")
    st.write("Temperature:", data.get("current_units", {}).get("temperature_2m"))
    st.write("Wind Speed:", data.get("current_units", {}).get("wind_speed_10m"))
    st.write("Rainfall:", data.get("current_units", {}).get("precipitation"))
    st.divider()
    st.markdown('<div class="section-heading">Current API Response</div>', unsafe_allow_html=True)
    st.json(current)
    st.divider()
    st.markdown('<div class="section-heading">Data Validation</div>', unsafe_allow_html=True)
    if temperature is not None:
        if temperature < 10:
            st.warning(f"The API returned {temperature}°C, which is unusually low for Buea. Verify this model reading.")
        elif temperature > 40:
            st.warning(f"The API returned {temperature}°C, which is unusually high for Buea. Verify the API response.")
        else:
            st.success(f"Temperature reading: {temperature}°C")
    st.write("Weather-model timestamp:", api_time)
    st.write("Local collection timestamp:", collection_time)
    st.caption("Open-Meteo current conditions are weather-model-based data and should not be treated as a direct reading from a physical thermometer.")

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")
st.markdown('<div class="footer-note">Buea Weather Intelligence Dashboard · Python · Streamlit · Pandas · Matplotlib · Open-Meteo</div>', unsafe_allow_html=True)
