# =============
# IMPORTS 
# =============
import streamlit as st
import os
 
from services.database_manager import DatabaseManager
from utils import DashboardManager, CSVLoader

os.makedirs("database", exist_ok=True)



class DashboardApp:
    """Wave Dashboard app handling multiple domains and CRUD actions."""
    def __init__(self):
        st.set_page_config(page_title="Wave - Dashboard", layout="wide", page_icon="assets/logo.png")
        self.session_state()
        self.page_banner()

        self.db = DatabaseManager("database/platform.db") 
        self.db.connect()
        
        self.csv_loader = CSVLoader(self.db)
        self.dashboard_manager = DashboardManager("database/platform.db")

        from pathlib import Path
        self.DATA_DIR = Path(__file__).parents[1] / "DATA"

        self.load_csv_data()
        
        if self.is_logged_in():
            self.run_sidebar()
        else:
            self.guard_login()

    def session_state(self):
        """Initialize session state variables."""

        if "logged_in" not in st.session_state:
            st.session_state.logged_in = False
        if "username" not in st.session_state:
            st.session_state.username = ""
        if "active_tab" not in st.session_state:
            st.session_state.active_tab = "Login"
        
    def is_logged_in(self) -> bool:
        return st.session_state.logged_in
    
    def load_csv_data(self):
        """Load CSVs into tables if empty."""
        self.csv_loader.load_csv_data(self.DATA_DIR / "cyber_incidents.csv", "cyber_incidents")
        self.csv_loader.load_csv_data(self.DATA_DIR / "it_tickets.csv", "it_tickets")
        self.csv_loader.load_csv_data(self.DATA_DIR / "datasets_metadata.csv", "datasets_metadata")

    
    def guard_login(self):
        """Redirect to login if not logged in."""
        if not st.session_state.logged_in:
            st.error("You must be logged in.")
            if st.button("Go to Login"):
                st.switch_page("Home.py")
            st.stop()
    
    def page_banner(self):
        """Page configuration and banner image."""
        st.image("assets/banner2.png", caption = "banner image", use_container_width=True)
    
    def run_sidebar(self):
        self.db.connect()  # make sure the connection is open
        """Handle sidebar for domain & action selection."""
        domain = st.sidebar.selectbox("Select Domain", ["Cybersecurity", "IT Operations", "Data Science"])
        options = st.sidebar.multiselect(
            "Select Actions", ["📄 View Records", "➕ Add New Record", "✏ Update / Delete"], default="📄 View Records"
            )
    
        
        # ------------------- ACTIONS -------------------
        domain_options = {
            "Cybersecurity": "cyber_incidents",
            "IT Operations": "it_tickets",
            "Data Science": "datasets_metadata"
        }

        table_name = domain_options[domain]

        if "📄 View Records" in options:
            self.dashboard_manager.view_records(table_name)
        if "➕ Add New Record" in options:
            self.dashboard_manager.view_records(table_name)
        if "✏ Update / Delete" in options:
            self.dashboard_manager.view_records(table_name)
            st.stop()
        
        self.render_logout()
    
    def render_logout(self):
        """Logout button."""
        st.divider()
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.success("Logged out!")
            st.switch_page("Home.py")


# ================== RUN DASHBOARD ==================
if __name__ == "__main__":
    DashboardApp()
