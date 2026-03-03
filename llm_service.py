import os
from dotenv import load_dotenv
from groq import Groq
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
print("groq api key loaded:", bool(GROQ_API_KEY))
client = Groq(api_key=GROQ_API_KEY)

def generate_weather_advice(city, temperature, humidity, wind_speed, weather_condition, alert, user_question=None):
    if not GROQ_API_KEY:
        return "AI advice is currently unavailable."

    # If user asked a question, answer it directly.
    if user_question:
        prompt = f"""
You are a weather assistant. Answer the user's question using the weather info.
City: {city}
Temperature: {temperature} °C
Humidity: {humidity} %
Wind Speed: {wind_speed} m/s
Condition: {weather_condition}
Alert: {alert}
User question: {user_question}
Rules:
- If the question is "Will it rain today?" then answer clearly like:
  "No, it is not expected to rain today." OR "Yes, rain is possible today."
- Use the "Condition" field as the main signal.
- Keep the answer to 1-2 lines.
"""
    else:
        # Default behavior: tips (your old output)
        prompt = f"""
City: {city}
Temperature: {temperature}°C
Humidity: {humidity}%
Wind Speed: {wind_speed} m/s
Condition: {weather_condition}
Alert: {alert}
Give 5-7 simple weather safety and clothing tips.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a helpful weather assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.2
        )

        return response.choices[0].message.content

    except Exception as e:
        print("Groq LLM error:", e)
        return "AI advice is currently unavailable."