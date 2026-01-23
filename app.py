import streamlit as st
from src.agent import process_user_message

st.set_page_config(page_title="AI Orchestrator", page_icon="🤖")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.header("🔧 System Status")
    st.success("✅ Brain: Llama 3.1 (State Machine)")
    if st.button("Hard Reset"):
        st.session_state.messages = []
        # Send a reset signal to the backend to clear the state
        process_user_message("reset") 
        st.rerun()

st.title("🤖 AI Orchestrator")

# 1. Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 2. Handle Input
if prompt := st.chat_input("Ask me to do something..."):
    # Show User Message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Get Response from Backend (The State Machine)
    with st.chat_message("assistant"):
        with st.spinner("Processing..."):
            response = process_user_message(prompt)
            st.markdown(response)
            
    # Save Assistant Message
    st.session_state.messages.append({"role": "assistant", "content": response})