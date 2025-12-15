"""
AI Analyser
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
from openai import OpenAI

# ==============================
# Import required local modules
# ==============================
from services.ai_assistant import AIAssistant
from services.database_manager import DatabaseManager

# Cybersecurity
from models.incidents import SecurityIncident

# IT Operations
from models.it_tickets import ITTicket

# Data Science
from models.dataset import Dataset

# ====================
# Path setup
# ====================
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

# Initialize file and folder path
DATA_DIR = os.path.join(ROOT_DIR, "DATA")
DB_FILE = os.path.join(DATA_DIR, "intelligence_platform.db")
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize database connections
db = DatabaseManager(DB_FILE)
db.connect() 
conn = db.conn
db.create_all_tables()

# Get data from tables, create global variables
incidents = SecurityIncident(db=db)
tickets = ITTicket(db=db)
datasets = Dataset(db=db)

# Get all data from the database tables
df_incidents = incidents.get_all_incidents() 
df_tickets = tickets.get_all_tickets()
df_datasets = datasets.get_all_datasets()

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

# CSS styling for Domain header
st.markdown(
    f"""
    <div style='font-weight:bold; font-size:28px; text-align:center;
    color:#0b3d91; border-bottom:3px solid #ff4b4b; margin-top:20px;'>{domain} Analyzer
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

    # Model selection
    model = st.selectbox("Model", ["gpt-4o", "gpt-4o-mini"], index=0)

    # Temperature selection
    temperature = st.slider(
        "Temperature", min_value=0.0, max_value=2.0, value=1.0, step=0.1,
        help="Higher values make output more random"
    )

# Perfrom streaming when displaying messages
def stream_assistant_response(client, assistant, model, temperature, assistant_icon=ASSISTANT_ICON):

    full_reply = ""

    # OpenAI Streaming response
    with st.spinner("Thinking..."):
        completion = client.chat.completions.create(
            model=model,
            messages=assistant.get_messages(),
            temperature=temperature,
            stream=True  # enable streaming
        )

        # Display assistant streaming response
        with st.chat_message("assistant", avatar=assistant_icon):
            container = st.empty()
            
            # Process each chunk as it arrives
            for chunk in completion:
                delta = chunk.choices[0].delta
                if delta.content:
                    full_reply += delta.content
                    container.markdown(full_reply + "▌")  # add cursor effect
            
            # Show final response without cursor
            container.markdown(full_reply)
    
    # Save the message in assistant session
    assistant.add_assistant_message(full_reply)
    
    return full_reply

# ===== Domain-Specific Analyzer =====

# Initialize selected domain placeholder
selected_item = None

# === Cybersecurity domain Analyzer ===
if domain == "Cybersecurity":

    # Convert incidents to a list
    incident_list = df_incidents .to_dict(orient="records")

    # User select incidents from dropdown menu
    selected_idx = st.selectbox(
        "Select incident to analyze:",
        range(len(incident_list)),
        format_func=lambda i: f"{incident_list[i]['id']}: {incident_list[i]['incident_type']} - {incident_list[i]['severity']}",
        key="incident_select"
    )

    # Display details of Cybersecurity 
    selected_item = incident_list[selected_idx]
    st.subheader("📋 Incident Details")
    st.write(selected_item)

    # Provide AI analysis for Cybersecurity
    if st.button("🤖 Analyze Incident", key="analyze_incident"):
        prompt = assistant.analyze_domain("Cybersecurity", incident=selected_item)
        assistant.add_user_message(prompt)
        reply = stream_assistant_response(client, assistant, model, temperature)

# === IT Operations domain Analyzer ===
elif domain == "IT Operations":

    # Convert tickets to a list
    ticket_list = df_tickets.to_dict(orient="records")

    # User select tickets from dropdown menu
    selected_idx = st.selectbox(
        "Select ticket to analyze:",
        range(len(ticket_list)),
        format_func=lambda i: f"{ticket_list[i]['ticket_id']}: {ticket_list[i]['subject']} - {ticket_list[i]['priority']}",
        key="ticket_select"
    )

    # Display details of IT Operations
    selected_item = ticket_list[selected_idx]
    st.subheader("📋 Ticket Details")
    st.write(selected_item)

    # Provide AI analysis for IT Operations
    if st.button("🤖 Analyze Dataset", key="analyze_dataset"):
        prompt = assistant.analyze_domain("IT Operations", ticket=selected_item)
        assistant.add_user_message(prompt)
        reply = stream_assistant_response(client, assistant, model, temperature)

# === Data Science domain Analyzer ===
elif domain == "Data Science":

    # Convert Data Science to a list
    dataset_list = df_datasets.to_dict(orient="records")

    # Display details of Data Science
    selected_idx = st.selectbox(
        "Select dataset to analyze:",
        range(len(dataset_list)),
        format_func=lambda i: f"{dataset_list[i]['dataset_name']} - {dataset_list[i]['category']}",
        key="dataset_select"
    )

    # Display details of Data Science
    selected_item = dataset_list[selected_idx]
    st.subheader("📋 Dataset Details")
    st.write(selected_item)

    # Provide AI analysis for Data Science
    if st.button("🤖 Analyze Dataset", key="analyze_dataset"):
        prompt = assistant.analyze_domain("Data Science", dataset=selected_item)
        assistant.add_user_message(prompt)
        reply = stream_assistant_response(client, assistant, model, temperature)

            
# Logout button
if st.button("Log Out"):

    # Update login state
    st.session_state.logged_in = False
    # Display success message
    st.success("Logged out!")
    # Redirect user to Home page
    st.switch_page("Home.py")
