# wave_app.py
import streamlit as st
from services.auth_manager import (
    Password_Hasher,
    PasswordValidator,
    SessionManager,
    AuthManager
    
)
from services.database_manager import DatabaseManager

# Make sure the folder exists
import os
os.makedirs("database", exist_ok=True)


class WaveApp:
    """Class to handle Wave login & registration UI."""
    def __init__(self):
        st.set_page_config(page_title="Wave - Homepage", layout="wide", page_icon="assets/logo.png")
        self.session_state()
        self.page_banner()
        self.password_hasher = Password_Hasher()
        self.db = DatabaseManager("database/platform.db")
        self.db.connect()
        self.auth = AuthManager(self.db, self.password_hasher)
        self.password_validator = PasswordValidator()
        
        if self.is_logged_in():
            self.display_logged_in()
        else:
            self.display_tabs()

    def session_state(self):
        """Initialize session state variables."""

        if "logged_in" not in st.session_state:
            st.session_state.logged_in = False
        if "username" not in st.session_state:
            st.session_state.username = ""
        if "active_tab" not in st.session_state:
            st.session_state.active_tab = "Login"

    def page_banner(self):
        st.image("assets/banner.png", caption="banner image", use_container_width=True)
        st.markdown(
            """
            <h1 style='display:flex; align-items:center; gap:10px;'>
                <img src="https://cdn-icons-png.flaticon.com/512/3064/3064197.png" width="35"/>
                 Welcome to Wave
            </h1>
            """,
            unsafe_allow_html=True
        )
        st.caption("Register / Login")

    def is_logged_in(self) -> bool:
        return st.session_state.logged_in

    def display_logged_in(self):
        st.success(f"Already logged in as **{st.session_state.username}**.")
        if st.button("🔗 Dashboard"):
            st.switch_page("pages/1_Dashboard.py")
        st.stop()

    def display_tabs(self):
        tab_login, tab_register = st.tabs(["Login", "Register"])
        self.display_login_tab(tab_login)
        self.display_register_tab(tab_register)

    def display_login_tab(self, tab):
        with tab:
            st.subheader("Login")
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")

            if st.button("Log In", type="primary"):
                self.handle_login(login_username, login_password)

            if st.session_state.logged_in:
                if st.button("🔗 Dashboard"):
                    st.switch_page("pages/1_Dashboard.py")

    def handle_login(self, username, password):
        if not username:
            st.error("❌ Username must not be empty.")
        elif not password:
            st.error("❌ Password must not be empty.")
        elif not self.auth.user_exists(username):
            st.error(f"❌ Username '{username}' not found. Please register first.")
        else:
            user_data, message = self.auth.login_user(username, password)
            if user_data:
                st.session_state.logged_in = True
                st.session_state.username = user_data.get_username()
                st.success(f"🎉 Welcome back, {user_data.get_username()}!")
                SessionManager.create_session(user_data.get_username())
                st.balloons()
            else:
                st.error(message)

    def display_register_tab(self, tab):
        with tab:
            st.subheader("Register")
            new_username = st.text_input("Username", key="register_username")
            new_password = st.text_input("Password", type="password", key="register_password")
            confirm_password = st.text_input("Confirm password", type="password", key="register_confirm")

            role_options = ["user", "admin", "analyst"]
            selected_role = st.selectbox("Select your role", role_options)

            if st.button("Create account"):
                self.handle_registration(new_username, new_password, confirm_password, selected_role)

    def handle_registration(self, username, password, confirm, role):
        valid_user, msg_user = self.password_validator.validate_username(username)
        if not valid_user:
            st.error(msg_user)
        elif self.auth.user_exists(username):
            st.error("Username already exists.")
        else:
            valid_pass, msg_pass = self.password_validator.validate_password(password, username)
            if not valid_pass:
                st.error(msg_pass)
            else:
                strength_ok, strength_msg = self.password_validator.check_password_strength(password)
                strength_bar = {"Weak": 0.25, "Moderate": 0.66, "Strong": 1.0}
                st.progress(strength_bar.get(strength_msg.split()[0], 0.25))
                st.info(strength_msg)

                if not strength_ok:
                    st.error("Please choose a stronger password.")
                elif password != confirm:
                    st.error("Passwords do not match.")
                else:
                    if self.auth.register_user(username, password, role=role):
                        st.balloons()
                        st.success(f"✅ Account created with role '{role}'! You can now log in.")
                        st.session_state.active_tab = "Login"
                        st.session_state.account_created = True
                    else:
                        st.error("❌ Registration failed. Try again.")


# ----------------- Run the App -----------------
if __name__ == "__main__":
    WaveApp()
