import requests
import os
from dotenv import load_dotenv
load_dotenv()

def get_weather_data(city, api_key):
    try:
        api_key = api_key or os.getenv("OPENWEATHER_API_KEY")

        if not api_key:
            return {"error": "API key missing"}

        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

        res = requests.get(url)
        return res.json()

    except Exception as e:
        return {"error": str(e)}


def get_weather_data_by_coords(lat, lon, weather_api_key=None):
    try:
        api_key = weather_api_key or os.getenv("OPENWEATHER_API_KEY")

        if not api_key:
            return {"error": "API key missing"}

        url = (
            f"https://api.openweathermap.org/data/2.5/weather?"
            f"lat={lat}&lon={lon}&appid={api_key}&units=metric"
        )

        res = requests.get(url)
        return res.json()

    except Exception as e:
        return {"error": str(e)}
