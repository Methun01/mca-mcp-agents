import ollama

# System Prompt: This tells the AI who it is and how to behave
SYSTEM_PROMPT = """
You are an AI Orchestrator Agent running locally on the user's PC.
Your goal is to assist the user by effectively using the tools available to you.
For now, you are in 'Chat Mode' only. 
Answer concisely and professionally.
"""

def query_llm(user_input, chat_history=[]):
    """
    Sends the user input + conversation history to your local Llama 3.1
    """
    try:
        # 1. Format the history structure for Llama
        messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
        
        # Add previous chat history (if any)
        # We assume chat_history is already a list of dicts: {'role': 'user'/'assistant', 'content': '...'}
        messages.extend(chat_history)
        
        # Add the current user question
        messages.append({'role': 'user', 'content': user_input})

        # 2. Connect to the local model
        # stream=False means we wait for the full answer at once
        response = ollama.chat(
            model='llama3.1',
            messages=messages,
        )

        # 3. Extract just the text from the response
        return response['message']['content']

    except Exception as e:
        return f"❌ Connection Error: Is Ollama running? Details: {str(e)}"

# --- Test Block ---
# This allows you to run 'python src/agent.py' to test without the UI
if __name__ == "__main__":
    print("🤖 Testing connection to Llama 3.1...")
    reply = query_llm("Hello! Are you working?")
    print(f"\n💬 AI Response:\n{reply}")