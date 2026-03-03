import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib


# creates 800 samples
np.random.seed(42)
data=pd.DataFrame({"temperature":np.random.randint(-10, 45, 800),   
                   "humidity": np.random.randint(10, 100, 800),
                   "wind_speed": np.random.randint(0, 40, 800)})
def create_alert(temp):
    if temp > 35:
        return "heat alert"
    elif temp<5:
        return"cold alert"
    return "normal"
data["alert"]=data["temperature"].apply(create_alert)
# it applies alert logic for every row
X = data[["temperature", "humidity", "wind_speed"]]
y = data["alert"]

model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X,y)
joblib.dump(model, "weather_model.pkl")
# saves the trained model to disk 
print("model trained and saved weather model.pkl")

