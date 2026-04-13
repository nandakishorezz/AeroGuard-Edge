import random
import time
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage,SystemMessage

os.environ["GOOGLE_API_KEY"] = "AIzaSyA1AoUkX0npofumWGtYgGQBwvCs40Ea9rM"

edge_ai=ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)

def read_drone_sensors():
    """Simulates reading data from Pixhawk and environmental sensors."""
    return {
        "battery_percent": random.randint(15, 100),
        "wind_speed_kmh": round(random.uniform(2.0, 35.0), 1),
        "rain_probability": random.randint(0, 80)
    }

# --- 3. THE EDGE AI LOGIC ---
def evaluate_flight_safety(telemetry):
    print("\n🚁 AERO-GUARD EDGE: Analyzing telemetry for takeoff...")
    print(f"📊 Live Data: Battery: {telemetry['battery_percent']}%, Wind: {telemetry['wind_speed_kmh']}km/h, Rain: {telemetry['rain_probability']}%")
    
    # Deterministic Guardrail (Hard rules the AI cannot override)
    if telemetry['battery_percent'] < 20:
        return "🛑 SYSTEM ABORT: Battery critically low. Hardware override."
        
    # AI Evaluation (Nuanced reasoning based on conditions)
    prompt = f"""
    You are the onboard safety AI for an agricultural drone.
    Evaluate this telemetry: {telemetry}
    
    Rules for flight:
    - Wind > 25 km/h is dangerous.
    - Rain > 40% risks water damage to the motors.
    - Battery must be > 20%.
    
    If safe, reply EXACTLY with 'STATUS: CLEARED FOR TAKEOFF'.
    If unsafe, reply with 'STATUS: ABORT' and a 1-sentence technical reason why.
    """
    
    response = edge_ai.invoke([
        SystemMessage(content="You are a strict, ultra-safe drone flight controller."),
        HumanMessage(content=prompt)
    ])
    
    return response.content

# --- 4. EXECUTION LOOP ---
if __name__ == "__main__":
    print("Initializing Drone Subsystems...")
    time.sleep(1)
    
    # Simulate 3 different flight attempts
    for attempt in range(1, 4):
        print(f"\n--- Flight Request {attempt} ---")
        current_telemetry = read_drone_sensors()
        decision = evaluate_flight_safety(current_telemetry)
        
        print(f"🤖 Edge AI Decision: {decision}")
        
        # If cleared, the drone would theoretically fly and take photos. 
        if "CLEARED" in decision:
            print("🚀 Drone is launching... transitioning to mission phase.")
            break # Stop testing once we get a successful launch
        else:
            print("⏳ Waiting for better conditions...")
            time.sleep(2)