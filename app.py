import streamlit as st
import requests
import time
from PIL import Image
import io

# --- 1. UI CONFIGURATION ---
st.set_page_config(page_title="AeroGuard Command Center", page_icon="🚁", layout="wide")

st.title("🚁 AeroGuard: Edge-to-Cloud Command Center")
st.markdown("Monitor live telemetry and autonomous AI decision-making for agricultural drone fleets.")
st.divider()

# --- 2. LAYOUT: TWO COLUMNS ---
col1, col2 = st.columns([1, 2])

with col1:
    st.header("📡 Live Telemetry")
    # Simulating the drone's edge sensor readings
    st.metric(label="🔋 Battery Level", value="85%", delta="-2%")
    st.metric(label="💨 Wind Speed", value="12.0 km/h", delta="Safe")
    st.metric(label="🌧️ Rain Probability", value="10%", delta="Clear")
    
    st.divider()
    st.header("📸 Camera Feed")
    st.markdown("Upload a captured anomaly from the drone's camera.")
    
    # File uploader for the user to simulate the drone taking a picture
    uploaded_file = st.file_uploader("Select Crop Image", type=["jpg", "jpeg", "png"])

with col2:
    st.header("☁️ Cloud War Room Analysis")
    
    if uploaded_file is not None:
        # Display the uploaded image
        image = Image.open(uploaded_file)
        st.image(image, caption="Anomaly Detected at Sector 4", use_container_width=True)
        
        # Action Button to trigger the API
        if st.button("🚀 Transmit to Cloud AI", type="primary", use_container_width=True):
            
            with st.spinner('Transmitting payload to AeroGuard Cloud Server...'):
                time.sleep(1) # Fake delay for dramatic effect
                
                try:
                    # Reset the file pointer to the beginning before sending
                    uploaded_file.seek(0)
                    
                    # Package the file for the POST request
                    files = {"file": (uploaded_file.name, uploaded_file, "image/jpeg")}
                    
                    # Call the FastAPI server you built in Phase 3!
                    # (Ensure cloud_server.py is running in another terminal)
                    response = requests.post("http://localhost:8000/analyze-crop", files=files)
                    
                    if response.status_code == 200:
                        cloud_data = response.json()
                        treatment_plan = cloud_data.get("treatment_plan", "Error parsing plan.")
                        
                        st.success("Transmission Received & Analyzed!")
                        
                        # Display the result in a nice UI box
                        st.info("**Final Executable Plan:**")
                        st.write(treatment_plan)
                        
                        # Add a visual confirmation of the safety guardrail
                        st.caption("🛡️ Verified by LangGraph Safety Reviewer: Biopesticides Only.")
                        
                    else:
                        st.error(f"Cloud API Error: {response.status_code}")
                        
                except Exception as e:
                    st.error(f"Connection Failed. Is your FastAPI server running? Error: {e}")
    else:
        st.info("Awaiting visual payload from drone...")