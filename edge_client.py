import random
import time
import requests

# ... (Keep your read_drone_sensors and evaluate_flight_safety functions from Day 1 exactly as they are) ...

def read_drone_sensors():
    return {"battery_percent": 85, "wind_speed_kmh": 12.0, "rain_probability": 10} # Hardcoded to pass for testing

def evaluate_flight_safety(telemetry):
    return "STATUS: CLEARED FOR TAKEOFF"

if __name__ == "__main__":
    print("Initializing Drone Subsystems...")
    time.sleep(1)
    
    current_telemetry = read_drone_sensors()
    decision = evaluate_flight_safety(current_telemetry)
    
    if "CLEARED" in decision:
        print("🚀 Drone launched. Arrived at Sector 4.")
        print("📸 Camera activated. Capturing anomaly...")
        time.sleep(2)
        
        # The drone captures the image (make sure brownspot.jpg is in your folder)
        image_filename = "lb2.jpg" 
        
        print("📡 Transmitting payload to AeroGuard Cloud...")
        # Make the HTTP POST request to your FastAPI server
        try:
            with open(image_filename, 'rb') as f:
                files = {'file': (image_filename, f, 'image/jpeg')}
                # Send it to the local cloud server we just built
                response = requests.post("http://localhost:8000/analyze-crop", files=files)
            
            # Read the JSON response from the cloud
            cloud_data = response.json()
            print("\n📥 RECEIVED MISSION UPDATE FROM CLOUD:")
            print("="*60)
            print(cloud_data['treatment_plan'])
            print("="*60)
            
        except Exception as e:
            print(f"❌ Connection to cloud failed: {e}")