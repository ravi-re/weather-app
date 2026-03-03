import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os
load_dotenv()
# reads all enviroment values from env. and keeps them in the system enviroment 
from streamlit_geolocation  import streamlit_geolocation
from api_service import get_weather_data, get_weather_data_by_coords
from ml_model import load_model, predict_alert
from db_mysql import insert_weather , fetch_history
from llm_service import generate_weather_advice

st.set_page_config(page_title="weather alert app include ai and ml", layout="wide")
st.title("weather alert app")

model = load_model()
# reads saved model file from disk
if model is None:
    st.error("ML Model not found, run: python train_model.py")
    st.stop()
# if model is missing we cannot run the predictions
st.sidebar.header("API key Setup")
weather_api_key = os.getenv("OPENWEATHER_API_KEY")
# here i am loading the openweather api key
mode = st.sidebar.radio("choose location mode", ["Live Location","Search City"])

city = None
weather = None
location = None
temperature = None
humidity = None
wind_speed = None
weather_condition= None
alert = None

if mode == "Search City":
    city = st.text_input("City", placeholder = "example: dallas")
# shows text input when i select the search mode
elif mode == "Live Location":
    st.info("getting live location....")
    location = streamlit_geolocation()
# it fetches geolocation when live mode is selected
# requests browser location and gives lat/lon
    if not location:
        st.error("location is none , please allow location access")
        st.stop()
    lat = location.get("latitude")
    lon = location.get("longitude")

    if lat is None or lon is None:
        st.error(F"latitide./longitude is none")
        st.stop()
        st.success(f"location found:{lat},{lon}")
        # if either one is not found it gives an error
# here it gives the output when we click on it
if st.button("predict"):
    if mode == "Search City":
        if not city or city.strip() == "":
            st.error("Please enter a city name")
            st.stop()

        weather = get_weather_data(city, weather_api_key)

    else:  # Live Location
        if not location:
            st.warning("please allow location")
            st.stop()

        lat = location.get("latitude")
        lon = location.get("longitude")

        weather = get_weather_data_by_coords(lat, lon, weather_api_key)
        city = weather.get("name", "Live Location")
        # we are extracting city from api response

# error handlings
    if weather is None:
        st.error(" Weather API returned None")
        st.stop()

    if isinstance(weather, dict) and "error" in weather:
        st.error(f"API Error: {weather['error']}")
        st.stop()

    if "cod" in weather and str(weather["cod"]) != "200":
        st.error(f" API Error: {weather.get('message')}")
        st.stop()

# this transfers json into simpke values used for the ml and ui  
    temperature = weather.get("main", {}).get("temp")
    humidity = weather.get("main",{}).get("humidity")
    wind_speed = weather.get("wind", {}).get("speed")
    weather_condition = weather.get("weather", [{}])[0].get("description")
# alert uses the trained model to classify weather risks
    alert = predict_alert(model, temperature, humidity, wind_speed)
    insert_weather(city, temperature, humidity, wind_speed, weather_condition, alert)

    st.session_state.city = city
    st.session_state.temperature = temperature
    st.session_state.humidity = humidity
    st.session_state.wind_speed = wind_speed
    st.session_state.weather_condition = weather_condition
    st.session_state.alert = alert
    
# values gets saved in db
    st.success(f"weather fetched for {city}")
    st.write(f" temp:{temperature} C")
    st.write(f"humidity:{humidity} %")
    st.write(f" wind:{wind_speed}m/s")
    st.write(F"condition:{weather_condition}")
    st.write(f" alert: {alert}")
    fig, ax = plt.subplots()
    ax.bar(["temp", "humidity", "wind"], [ temperature, humidity, wind_speed])
    st.pyplot(fig)
# shows the comparison bar/
# Ai assistant feature
# it gives language recommendation 
    st.subheader("LLM Advice")
    with st.spinner("Generating advice...."):
        advice = generate_weather_advice(city, temperature, humidity, wind_speed,weather_condition , alert)
    st.write(advice)
st.divider()
if "temperature" in st.session_state:
    st.subheader("🤖 AI Weather Chatbot")
    # initialize chat history
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Hi! Ask me anything about today’s weather."
            }
        ]

    # show chat history
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    # chat input
    user_question = st.chat_input("Ask something like: Will it rain today?")
    if user_question:
        st.session_state.chat_messages.append(
            {"role": "user", "content": user_question}
        )
        with st.chat_message("user"):
            st.write(user_question)

        bot_reply = generate_weather_advice(
            st.session_state.city,
            st.session_state.temperature,
            st.session_state.humidity,
            st.session_state.wind_speed,
            st.session_state.weather_condition,
            st.session_state.alert,
            user_question=user_question
        )

        st.session_state.chat_messages.append(
            {"role": "assistant", "content": bot_reply}
        )
 
        with st.chat_message("assistant"):
            st.write(bot_reply)
        
        with st.chat_message("assistant"):
             st.subheader("Saved history in (mysql)")

rows = fetch_history(limit=20)
if rows:
    df = pd.DataFrame(rows,columns=["ID", "City","temp", "humidity", "wind", "condition","alert", "time"])
    st.dataframe(df,  use_container_width=True)
else:
    st.info("no records found.")



        