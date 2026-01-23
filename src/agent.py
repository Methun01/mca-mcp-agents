import ollama
import json
from src.tootls.email_tools import send_email_tool, read_inbox_tool

# =============================================================================
# 🔧 TOOL REGISTRY
# =============================================================================

TOOL_CONFIG = {
    "send_email": ["to_email", "subject", "body"],
    "read_inbox": []
}

TOOL_HANDLERS = {
    "send_email": send_email_tool,
    "read_inbox": read_inbox_tool
}

# =============================================================================
# 🧠 DYNAMIC PROMPT GENERATION (The Fix)
# =============================================================================
def generate_system_prompt():
    # We automatically build the rules from the config so the AI knows valid keys
    tool_rules = []
    for tool_name, args in TOOL_CONFIG.items():
        if args:
            tool_rules.append(f"- {tool_name}: Arguments {json.dumps(args)}")
        else:
            tool_rules.append(f"- {tool_name}: No arguments")
            
    rules_text = "\n".join(tool_rules)
    
    return f"""
You are an entity extractor. Output JSON ONLY.

AVAILABLE TOOLS & REQUIRED ARGUMENTS:
{rules_text}

RULES:
1. USE EXACT ARGUMENT NAMES defined above. Do not make up keys like 'recipient_email'.
2. If user cancels, set intent to null.
3. If user says "yes" to confirm, return existing intent.

FORMAT:
{{
  "intent": "tool_name", 
  "args": {{ "arg_name": "value" }}
}}
"""

# =============================================================================
# ⚙️ STATE MACHINE
# =============================================================================

class AgentState:
    def __init__(self):
        self.phase = "IDLE"
        self.intent = None
        self.tool_args = {}
        self.required_fields = TOOL_CONFIG

current_state = AgentState()

# --- 1. THE OBSERVER ---
def analyze_input(user_input):
    # We generate the prompt dynamically now
    messages = [
        {'role': 'system', 'content': generate_system_prompt()},
        {'role': 'user', 'content': f"Current Input: {user_input}"}
    ]
    try:
        response = ollama.chat(model='llama3.1', messages=messages)
        content = response['message']['content']
        if "{" in content and "}" in content:
            json_str = content[content.find("{"):content.rfind("}")+1]
            return json.loads(json_str)
        return {"intent": None, "args": {}}
    except:
        return {"intent": None, "args": {}}

# --- 2. THE GATEKEEPER ---
def compute_missing_fields(state):
    if not state.intent: return []
    required = state.required_fields.get(state.intent, [])
    return [field for field in required if not state.tool_args.get(field)]

def process_user_message(user_input):
    global current_state
    
    # [GUARD] Execution Lock
    if current_state.phase == "EXECUTING":
        return "⏳ Please wait, still executing..."

    # [GUARD] Reset
    if user_input.lower() in ["cancel", "stop", "reset", "no"]:
        current_state = AgentState()
        return "🛑 Operation cancelled."

    # --- PHASE: CONFIRMATION ---
    if current_state.phase == "AWAITING_CONFIRMATION":
        if user_input.lower() in ["yes", "confirm", "send", "do it"]:
            current_state.phase = "EXECUTING"
            return execute_tool(current_state)
        return "⚠️ I am waiting for your confirmation. Type **'YES'** to proceed or **'CANCEL'** to stop."

    # --- PHASE: ANALYSIS ---
    analysis = analyze_input(user_input)
    
    if analysis.get("intent") in TOOL_CONFIG:
        current_state.intent = analysis["intent"]
    
    new_args = analysis.get("args", {})
    for k, v in new_args.items():
        if v: current_state.tool_args[k] = v

    # --- PHASE: VALIDATION ---
    if not current_state.intent:
        return "I didn't understand. Available tools: " + ", ".join(TOOL_CONFIG.keys())

    missing = compute_missing_fields(current_state)
    
    if missing:
        current_state.phase = "COLLECTING"
        return f"Preparing to **{current_state.intent}**. Missing details: **{', '.join(missing)}**."
    
    # --- PHASE: READY ---
    current_state.phase = "AWAITING_CONFIRMATION"
    args_summary = "\n".join([f"- {k}: {v}" for k, v in current_state.tool_args.items()])
    return f"📝 **Confirm Action**\n\nTool: `{current_state.intent}`\n\n{args_summary}\n\nType **'YES'** to execute."

# --- 3. THE EXECUTOR ---
def execute_tool(state):
    print(f"[EXECUTING] Running: {state.intent}")
    try:
        handler_func = TOOL_HANDLERS.get(state.intent)
        if not handler_func: raise ValueError("Tool not found")

        # The Fix: The args will now match because the Prompt forces them to match
        result = handler_func(**state.tool_args)
            
        current_state = AgentState()
        return f"✅ **Success!**\n\n{result}"
    except Exception as e:
        current_state = AgentState()
        return f"❌ Execution Failed: {str(e)}"