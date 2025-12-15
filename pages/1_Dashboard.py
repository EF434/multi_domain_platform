"""
Dashboard
Name: Emaan Fatima
MISIS: M01041173
"""

# ====================
# Required Imports 
# ====================
import streamlit as st
import os
import sys

# ====================
# Path setup
# ====================

# Find folder where this file is saved
CURRENT_DIR = os.path.dirname(__file__) 

# Find main project folder
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))  

# Find database folder in project
PROJECT_DATA_DIR = os.path.join(PROJECT_ROOT, "database")  


# ==============================
# Import required local modules
# ==============================
from services.database_manager import DatabaseManager
from services.utils import DashboardManager

# Initialize the dashboard manager
dashboard = DashboardManager()

# Initialize file and folder path
DB_DIR = "DATA"
DB_FILE = os.path.join(DB_DIR, "intelligence_platform.db")
os.makedirs(DB_DIR, exist_ok=True)

# Initialize database connections
db = DatabaseManager(DB_FILE)
db.connect() 
db.create_all_tables()

# Load CSV files into their tables
db.load_csv_into_table(os.path.join(PROJECT_DATA_DIR, "cyber_incidents.csv"), "cyber_incidents")
db.load_csv_into_table(os.path.join(PROJECT_DATA_DIR, "it_tickets.csv"), "it_tickets")
db.load_csv_into_table(os.path.join(PROJECT_DATA_DIR, "datasets_metadata.csv"), "datasets_metadata")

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

# Page configuration 
st.set_page_config(page_title="Wave - Dashboard", layout="wide", page_icon="assets/logo.png")

# Display banner
st.image("assets/banner2.png", caption = "banner image", use_container_width=True)

# Sidebar for selecting domain and options
domain_selection = st.sidebar.selectbox("Select Domain", ["Cybersecurity", "IT Operations", "Data Science"])

# Define options list
available_options =  ["📄 View Records", "➕ Add New Record", "✏ Update / Delete"]

# Display options list on sidebar
option_selection = st.sidebar.multiselect(
    "Select Options", available_options, default="📄 View Records"
    )

# Select database table based on sidebar domain choice
domain_options = {
    "Cybersecurity": "cyber_incidents",
    "IT Operations": "it_tickets",
    "Data Science": "datasets_metadata"
}

# Fetch database table based on user domain selection
selected_table = domain_options[domain_selection]

# ================================================
# Call CRUD functions based on user choice 
# ================================================

# Display all records from selected database table
if "📄 View Records" in option_selection or st.session_state.get("show_records", False):
    dashboard.view_records(selected_table)
    st.session_state.show_records = False 

# Add new record to the selected database table
if "➕ Add New Record" in option_selection:
    dashboard.add_new_record(selected_table)

# Manipulate the selected database table
if "✏ Update / Delete" in option_selection:
    dashboard.update_delete_record(selected_table)
    st.stop()

# --- LOGOUT ---
st.divider()

# Logout button
if st.button("Log Out"):

    # Update login state
    st.session_state.logged_in = False
    # Display message
    st.success("Logged out!")
    # Redirect user to Home page
    st.switch_page("Home.py")

