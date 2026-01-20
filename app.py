import streamlit as st
from src.agent import query_llm

# --- Page Config ---
st.set_page_config(page_title="AI Orchestrator", page_icon="🤖", layout="centered")

# --- Session State (Memory) ---
# This keeps the chat history alive while the app is running
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Sidebar ---
with st.sidebar:
    st.header("🔧 System Status")
    st.success("✅ Brain: Llama 3.1 (Local)")
    
    # Button to reset the conversation
    if st.button("Clear Memory"):
        st.session_state.messages = []
        st.rerun()

# --- Main Interface ---
st.title("🤖 AI Orchestrator Agent")

# 1. Display Chat History (The previous messages)
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 2. Handle New User Input
if prompt := st.chat_input("Ask me to do something..."):
    # Show user message immediately
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Save user message to memory
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Get AI Response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            # Call the function we wrote in agent.py
            # We pass the history (excluding the last system prompt logic handled inside)
            response = query_llm(prompt, st.session_state.messages[:-1])
            st.markdown(response)
    
    # Save AI response to memory
    st.session_state.messages.append({"role": "assistant", "content": response})