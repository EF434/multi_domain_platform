"""
AI Assistant
Name: Emaan Fatima
MISIS: M01041173

"""

# ====================
# Required Imports 
# ====================
import os
import sys
from pathlib import Path
import streamlit as st
from services.ai_assistant import AIAssistant

# Import OpenAI and common API exceptions
from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError

# ====================
# Path setup
# ====================

# Get the main project root 
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project root to sys.path for local module imports
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

# =========================
# Data Directory Setup
# =========================

# Define the data directory inside the project
DATA_DIR = PROJECT_ROOT / "DATA"
DATA_DIR.mkdir(parents=True, exist_ok=True) 

# Create folder for downloaded chats
CHAT_DOWNLOAD_DIR = DATA_DIR / "chat_downloads"
CHAT_DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)  

# Page configuration
st.set_page_config(page_title="Wave - AI Assistant", layout="wide", page_icon="assets/logo.png")

# Display banner
st.image("assets/banner4.png", caption="banner image", use_container_width=True)

# Initialize OpenAI client 
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"]) # API key from Streamlit secret


# --- LOGIN CHECK ---
# Initialize login state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --- Validate login ---
# Redirect if user is not logged in
if not st.session_state.logged_in:
    st.error("You must be logged in.")
    if st.button("Go to Login"):
        st.switch_page("Home.py")
    st.stop()

# Domain selection
domain = st.sidebar.selectbox("Select Domain", ["Cybersecurity", "IT Operations", "Data Science"])

# --- Initialize assistant in session_state ---
if "assistants" not in st.session_state:
    st.session_state.assistants = {}

# Create new domain chatbot if not found
if domain not in st.session_state.assistants:
    st.session_state.assistants[domain] = AIAssistant(domain)

# Get chatbot for current domain
assistant = st.session_state.assistants[domain]

# File path for custom avatars 
USER_ICON = "assets/user.png"          
ASSISTANT_ICON = "assets/chatbot.png"  

# CSS styling for header
st.markdown(
    f"""
    <div style='font-weight: bold; font-size:28px; text-align:center; 
    color:#0b3d91; border-bottom:3px solid #ff4b4b; margin-top:20px;'>{domain} Chatbot
    </div>
    """,
    unsafe_allow_html=True
)
st.caption("Powered by GPT-4o")

# Display previous messages in expander  (domain specific)
with st.expander("📜 Previous Chat History", expanded=True):
    for message in assistant.get_messages():
        avatar = USER_ICON if message["role"] == "user" else ASSISTANT_ICON
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])


# ---- Sidebar Options
with st.sidebar:
    st.subheader("Chat Controls")

    # Fetch messages from session state
    messages_domain = assistant.get_messages()

    # Display message count
    message_count = len([m for m in messages_domain if m["role"] != "system"])
    st.metric("Messages", message_count)

    # Clear chat button
    if st.button("🗑 Clear Chat", use_container_width=True):
        assistant.clear_chat()
        st.toast("Chat cleared!", icon="🧹")
        st.rerun()

    # ---- DOWNLOAD CHAT ----
    chat_filename = assistant.download_chat(CHAT_DOWNLOAD_DIR)

    # Download button
    with open(os.path.join(CHAT_DOWNLOAD_DIR, chat_filename), "rb") as file:
        st.sidebar.download_button(
            label="📥 Download Chat",
            data=file,
            file_name=chat_filename,
            mime="text/plain",
            use_container_width=True
        )   

    # Model selection
    model = st.selectbox("Model", ["gpt-4o", "gpt-4o-mini"], index=0)

    # Temperature selection
    temperature = st.slider(
        "Temperature", min_value=0.0, max_value=2.0, value=1.0, step=0.1,
        help="Higher values make output more random"
    )


# Display chat input box with a dynamic placeholder (domain specific)
prompt = st.chat_input(f"Ask about {domain.lower()}...")

# Display the user's message with user avatar
if prompt:
    assistant.add_user_message(prompt)

    with st.chat_message("user", avatar=USER_ICON ):
        st.markdown(prompt)
   
    try:
        # OpenAI Streaming response
        with st.spinner("Thinking..."):
            completion = client.chat.completions.create(
                model=model,
                messages = assistant.get_messages(),
                temperature=temperature,
                stream=True # enable streaming
            )

            # Display assistant streaming response
            with st.chat_message("assistant", avatar=ASSISTANT_ICON):
                container = st.empty() 
                full_reply = "" 

                # Process each chunk as it arrives
                for chunk in completion:
                    delta = chunk.choices[0].delta
                    if delta.content: 
                        full_reply += delta.content 
                        container.markdown(full_reply + "▌") # add cursor affect

                # Remove cursor and show final response
                container.markdown(full_reply) 

            # Save complete assistant message (domain specific)
            assistant.add_assistant_message(full_reply)


    # Error Handling with OpenAI API
    except APIConnectionError as e:
        st.error("Failed to connect to OpenAI API. Check your internet connection.")
        print(e.__cause__)
    except RateLimitError:
        st.error("Rate limit exceeded. Please wait and try again later.")
    except APIStatusError as e:
        st.error(f"OpenAI API returned an error: {e.status_code}")
        st.write(e.response)
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")

# Logout button
if st.button("Log Out"):

    # Update login state
    st.session_state.logged_in = False
    # Display success message
    st.success("Logged out!")
    # Redirect user to Home page
    st.switch_page("Home.py")

