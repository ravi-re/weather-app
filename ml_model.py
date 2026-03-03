import joblib 
import os
 
model_path ="weather_model.pkl"
def load_model():
    if not os.path.exists(model_path):
        return None
    return joblib.load(model_path)
def predict_alert(model, temperature,humidity, wind_speed):
    return model.predict([[temperature,humidity,wind_speed]])[0]
