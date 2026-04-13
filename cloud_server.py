import os
import shutil
from fastapi import FastAPI, UploadFile, File
import uvicorn
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

# --- 1. SETUP API & AI ---
os.environ["GOOGLE_API_KEY"] = "AIzaSyA1AoUkX0npofumWGtYgGQBwvCs40Ea9rM"
cloud_ai = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)

# Initialize FastAPI App
app = FastAPI(title="AeroGuard Cloud API")

# --- 2. PASTE YOUR LANGGRAPH CODE HERE ---
# (Include your WarRoomState, deterministic_safety_check, agronomist_node, 
# safety_reviewer_node, routing_logic, and workflow compilation exactly as they were)
class WarRoomState(TypedDict):
    image_path: str
    crop_diagnosis: str
    proposed_plan: str
    safety_feedback: str
    is_safe: str
    attempts: int

BANNED_CHEMICALS = ["ddt", "malathion", "paraquat", "lambda-cyhalothrin"]

def deterministic_safety_check(plan: str):
    plan_lower = plan.lower()
    for chemical in BANNED_CHEMICALS:
        if chemical in plan_lower:
            return False, f"HARDWARE OVERRIDE: {chemical.upper()} is strictly banned."
    return True, "Deterministic checks passed."

def agronomist_node(state: WarRoomState):
    feedback = f"Feedback: {state.get('safety_feedback', 'None')}." if state.get('safety_feedback') else ""
    prompt = f"Diagnose the crop in the image and recommend a treatment. Keep it to two sentences. {feedback}"
    
    import base64
    with open(state["image_path"], "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    message_content = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": f"data:image/jpeg;base64,{encoded_string}"}
    ]

    response = cloud_ai.invoke([
        SystemMessage(content="You are an expert agronomist."),
        HumanMessage(content=message_content)
    ])
    return {"proposed_plan": response.content, "attempts": state["attempts"] + 1}

def safety_reviewer_node(state: WarRoomState):
    plan = state["proposed_plan"]
    passed_hard_rules, error_msg = deterministic_safety_check(plan)
    if not passed_hard_rules:
        return {"safety_feedback": error_msg, "is_safe": "NO"}
        
    prompt = f"Review this plan: '{plan}'. Ensure it uses eco-friendly biopesticides. If safe, reply EXACTLY with 'YES - Approved'. Otherwise, reply 'NO' and explain why."
    response = cloud_ai.invoke([SystemMessage(content="You are a safety auditor."), HumanMessage(content=prompt)])
    
    is_safe = "YES" if "YES" in response.content else "NO"
    return {"safety_feedback": response.content, "is_safe": is_safe}

def routing_logic(state: WarRoomState):
    if state["is_safe"] == "YES" or state["attempts"] >= 3: return END
    return "agronomist"

workflow = StateGraph(WarRoomState)
workflow.add_node("agronomist", agronomist_node)
workflow.add_node("safety_reviewer", safety_reviewer_node)
workflow.set_entry_point("agronomist")
workflow.add_edge("agronomist", "safety_reviewer")
workflow.add_conditional_edges("safety_reviewer", routing_logic)
cloud_app = workflow.compile()

# --- 3. THE FASTAPI ENDPOINT ---
@app.post("/analyze-crop")
async def analyze_crop_endpoint(file: UploadFile = File(...)):
    print(f"\n📡 RECEIVING DATA: Incoming image '{file.filename}' from drone...")
    
    # Save the incoming image temporarily
    temp_image_path = f"temp_{file.filename}"
    with open(temp_image_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    initial_payload = {
        "image_path": temp_image_path, 
        "crop_diagnosis": "", "proposed_plan": "", "safety_feedback": "", "is_safe": "UNKNOWN", "attempts": 0
    }
    
    print("⚙️ Executing LangGraph War Room...")
    final_state = cloud_app.invoke(initial_payload)
    
    # Clean up the temp image
    os.remove(temp_image_path)
    
    print("📤 SENDING RESPONSE: Transmission sent back to drone.")
    # Send the final plan back to the drone as a JSON response
    return {"status": "success", "treatment_plan": final_state.get("proposed_plan")}

if __name__ == "__main__":
    print("☁️ CLOUD SERVER: Booting up on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)