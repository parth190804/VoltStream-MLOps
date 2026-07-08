import time
import random
import requests
from datetime import datetime, timedelta

API_URL = "http://127.0.0.1:8000/energy/forecast"

print("🚀 Starting Accelerated Time Smart Grid Simulator (15-Min Intervals)...")
print("Press CTRL+C to stop the stream anytime.\n")

# Initialize virtual simulation time clock block
virtual_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

lag_1h = 3500.0
lag_2h = 3480.0
lag_24h = 3600.0

try:
    while True:
        # Step forward 15 virtual minutes every tick loop
        virtual_time += timedelta(minutes=15)
        hour = virtual_time.hour
        
        # Continuous natural thermodynamic waves
        if 5 <= hour <= 14:
            base_temp = 22.0 + (hour - 5) * 1.5
            base_humidity = 80.0 - (hour - 5) * 3.5
        elif 14 < hour <= 23:
            base_temp = 35.5 - (hour - 14) * 1.3
            base_humidity = 48.0 + (hour - 14) * 3.0
        else:
            base_temp = 23.8 - (hour * 0.5)
            base_humidity = 75.0 + (hour * 1.0)
            
        temperature = round(base_temp + random.uniform(-0.5, 0.5), 2)
        humidity = round(base_humidity + random.uniform(-1.5, 1.5), 1)
        
        payload = {
            "timestamp": virtual_time.isoformat(),
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "is_holiday": 0
        }
        
        params = {
            "lag_1h": round(lag_1h, 2),
            "lag_2h": round(lag_2h, 2),
            "lag_24h": round(lag_24h, 2)
        }
        
        try:
            response = requests.post(API_URL, json=payload, params=params)
            if response.status_code == 200:
                data = response.json()
                pred = data.get("predicted_consumption_mw", 0.0)
                
                print(f"📡 [VIRTUAL TIME: {virtual_time.strftime('%Y-%m-%d %H:%M')}]")
                print(f"   └── Sent -> Temp: {temperature}°C | Humidity: {humidity}%")
                print(f"   └── Recv -> Forecast: {pred:,.2f} MW")
                
                lag_2h = lag_1h
                lag_1h = pred
            else:
                print(f"⚠️ Backend returned error: {response.status_code}")
        except requests.exceptions.ConnectionError:
            print("❌ Backend offline! Ensure your Uvicorn server is active.")
            
        time.sleep(2)

except KeyboardInterrupt:
    print("\n🛑 Grid Simulator stream terminated cleanly.")