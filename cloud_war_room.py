import os
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

# --- 1. SETUP ---
os.environ["GOOGLE_API_KEY"] = "AIzaSyA1AoUkX0npofumWGtYgGQBwvCs40Ea9rM"
# We use Gemini Flash because it natively handles Multimodal (Image + Text) tasks
cloud_ai = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)

# --- 2. DEFINE THE STATE ---
class WarRoomState(TypedDict):
    image_path: str
    crop_diagnosis: str
    proposed_plan: str
    safety_feedback: str
    is_safe: str
    attempts: int

# --- 3. HARDCODED SECURITY (Deterministic Guardrail) ---
BANNED_CHEMICALS = ["ddt", "malathion", "paraquat", "lambda-cyhalothrin"]

def deterministic_safety_check(plan: str):
    """Intercepts the plan before the LLM even sees it."""
    plan_lower = plan.lower()
    for chemical in BANNED_CHEMICALS:
        if chemical in plan_lower:
            return False, f"HARDWARE OVERRIDE: {chemical.upper()} is strictly banned."
    return True, "Deterministic checks passed."

# --- 4. DEFINE THE AGENTS (NODES) ---

def agronomist_node(state: WarRoomState):
    print(f"\n👨‍🌾 AGRONOMIST (Attempt {state['attempts']}): Analyzing data and drafting plan...")
    
    # If there is safety feedback, the AI must read it and learn from its mistake!
    feedback = f"Feedback on previous rejected plan: {state.get('safety_feedback', 'None')}. Do not make the same mistake." if state.get('safety_feedback') else ""
    
    prompt = f"""
    You are the Lead Agronomist. 
    1. If a crop diagnosis is not provided, look at the image and diagnose the plant.
    2. Recommend a chemical or biological treatment plan.
    3. Keep your response to exactly two sentences.
    {feedback}
    """
    
    # We build a multimodal payload so the agent can "see" the image
    message_content = [{"type": "text", "text": prompt}]
    
    # Only attach the image if it exists (for testing flexibility)
    if os.path.exists(state["image_path"]):
        import base64
        with open(state["image_path"], "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        message_content.append({"type": "image_url", "image_url": f"data:image/jpeg;base64,{encoded_string}"})
    else:
        message_content[0]["text"] += f"\nNote: Image not found. Assume the crop has severe Locust Swarm damage."

    response = cloud_ai.invoke([
        SystemMessage(content="You are an expert, aggressive agronomist who wants to eradicate pests quickly."),
        HumanMessage(content=message_content)
    ])
    
    return {"proposed_plan": response.content, "attempts": state["attempts"] + 1}

def safety_reviewer_node(state: WarRoomState):
    print("🛡️ SAFETY REVIEWER: Checking plan against environmental regulations...")
    plan = state["proposed_plan"]
    
    # Layer 1: Deterministic Check (The Hardcoded Rules)
    passed_hard_rules, error_msg = deterministic_safety_check(plan)
    if not passed_hard_rules:
        print(f"   ❌ REJECTED BY GUARDRAIL: {error_msg}")
        return {"safety_feedback": error_msg, "is_safe": "NO"}
        
    # Layer 2: AI Nuance Check (The LLM Review)
    prompt = f"""
    Review this agricultural plan: '{plan}'. 
    Ensure it uses eco-friendly biopesticides. If it suggests highly toxic synthetic chemicals, reject it.
    If safe, reply EXACTLY with 'YES - Approved'. Otherwise, reply 'NO' and explain why.
    """
    response = cloud_ai.invoke([
        SystemMessage(content="You are an environmental safety auditor."),
        HumanMessage(content=prompt)
    ])
    
    feedback = response.content
    is_safe = "YES" if "YES" in feedback else "NO"
    
    if is_safe == "NO":
        print(f"   ❌ REJECTED BY AI: {feedback.strip()}")
    else:
        print("   ✅ APPROVED BY AI!")

    return {"safety_feedback": feedback, "is_safe": is_safe}

# --- 5. ROUTING LOGIC ---
def routing_logic(state: WarRoomState):
    if state["is_safe"] == "YES" or state["attempts"] >= 3:
        return END # End if safe, or if we hit the max retry limit
    return "agronomist"

# --- 6. BUILD AND COMPILE THE GRAPH ---
workflow = StateGraph(WarRoomState)
workflow.add_node("agronomist", agronomist_node)
workflow.add_node("safety_reviewer", safety_reviewer_node)
workflow.set_entry_point("agronomist")
workflow.add_edge("agronomist", "safety_reviewer")
workflow.add_conditional_edges("safety_reviewer", routing_logic)

cloud_app = workflow.compile()

# --- 7. EXECUTION (Simulating the Drone's Request) ---
if __name__ == "__main__":
    print("☁️ CLOUD WAR ROOM: Booting up multi-agent framework...")
    
    initial_payload = {
        "image_path": "image1.jpg", 
        "crop_diagnosis": "", 
        "proposed_plan": "", 
        "safety_feedback": "", 
        "is_safe": "UNKNOWN",
        "attempts": 0
    }
    
    print("📥 Incoming transmission from AeroGuard Edge...\n")
    
    # Use .invoke() to get the COMPLETE final state dictionary
    final_state = cloud_app.invoke(initial_payload)

    print("\n🏁 FINAL EXECUTABLE PLAN SENT BACK TO DRONE:")
    print("="*60)
    # Now we can safely grab the proposed plan from the final state memory
    print(final_state.get("proposed_plan", "Failed to generate safe plan."))
    print("="*60)