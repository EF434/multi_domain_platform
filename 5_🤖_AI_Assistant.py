"""
Wave AI Analyzer - Streamlit Frontend (OOP Version)
Author: Emaan
Description: AI analyzer dashboard for Cybersecurity, IT Operations, Data Science.
             Powered by OpenAI GPT models. Supports chat history, downloading, and analysis.
"""

import os
import sys
import streamlit as st
from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError

# ------------------- PATH SETUP -------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(BASE_DIR)

# ------------------- MODULES -------------------
from app.data.db import connect_database, save_message, load_messages
from app.data.schema import create_all_tables
from app.data.incidents import get_all_incidents
from app.data.tickets import get_all_tickets
from app.data.datasets import get_all_datasets
from app.data.users import get_user_by_username
from utils import get_assistant_prompt


class WaveAIAnalyzer:
    def __init__(self):
        # OpenAI client
        self.client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

        # Directories and paths
        self.DATA_DIR = os.path.join(BASE_DIR, "DATA")
        self.DB_FILE = os.path.join(self.DATA_DIR, "intelligence_platform.db")
        self.CHAT_DOWNLOAD_DIR = os.path.join(self.DATA_DIR, "chat_downloads")
        os.makedirs(self.CHAT_DOWNLOAD_DIR, exist_ok=True)

        # Avatars
        self.USER_ICON = "assets/user.png"
        self.ASSISTANT_ICON = "assets/chatbot.png"

        # Initialize
        self.setup_page()
        self.check_session()
        self.connect_db()
        self.load_data()
        self.select_domain()
        self.init_chat_history()
        self.render_domain_header()
        self.display_chat_history()
        self.sidebar_controls()
        self.handle_analysis()
        self.logout_button()

    # ------------------- PAGE CONFIG -------------------
    def setup_page(self):
        st.set_page_config(page_title="Wave - AI Analyzer", layout="wide", page_icon="assets/logo.png")
        st.image("assets/banner4.png", caption="banner image", use_container_width=True)

    # ------------------- LOGIN -------------------
    def check_session(self):
        if "logged_in" not in st.session_state:
            st.session_state.logged_in = False

        if not st.session_state.logged_in:
            st.error("You must be logged in.")
            if st.button("Go to Login"):
                st.switch_page("Home.py")
            st.stop()

        self.username = st.session_state.get("username")
        if not self.username:
            st.error("Username not found in session.")
            st.stop()

    # ------------------- DATABASE -------------------
    def connect_db(self):
        self.conn = connect_database(self.DB_FILE)
        create_all_tables(self.conn)

        # Fetch user
        user = get_user_by_username(self.conn, self.username)
        if user is None:
            st.error("User not found in database. Please login again.")
            st.stop()
        self.user_id = user[0]

    # ------------------- LOAD DATA -------------------
    def load_data(self):
        self.incidents = get_all_incidents(self.conn)
        self.tickets = get_all_tickets(self.conn)
        self.datasets = get_all_datasets(self.conn)

    # ------------------- DOMAIN -------------------
    def select_domain(self):
        self.domain = st.selectbox("Select Domain", ["Cybersecurity", "IT Operations", "Data Science"])
        self.assistant_prompt = get_assistant_prompt(self.domain)
        self.user_key = f"{self.username}_{self.domain}"

    # ------------------- CHAT HISTORY -------------------
    def init_chat_history(self):
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = {}

        if self.user_key not in st.session_state.chat_history:
            messages = load_messages(self.conn, self.user_id, self.domain)
            if not messages or messages[0]["role"] != "system":
                messages.insert(0, {"role": "system", "content": self.assistant_prompt})
            st.session_state.chat_history[self.user_key] = messages

        self.messages = st.session_state.chat_history[self.user_key]

    # ------------------- DOMAIN HEADER -------------------
    def render_domain_header(self):
        st.markdown(
            f"""
            <div style='font-weight:bold; font-size:28px; text-align:center;
            color:#0b3d91; border-bottom:3px solid #ff4b4b; margin-top:20px;'>{self.domain} Analyzer
            </div>
            """,
            unsafe_allow_html=True
        )
        st.caption("Powered by GPT-4o")

    # ------------------- DISPLAY CHAT -------------------
    def display_chat_history(self):
        with st.expander("📜 Previous Chat History", expanded=False):
            for message in self.messages:
                if message["role"] != "system":
                    avatar = self.USER_ICON if message["role"] == "user" else self.ASSISTANT_ICON
                    with st.chat_message(message["role"], avatar=avatar):
                        st.markdown(message["content"])

    # ------------------- SIDEBAR CONTROLS -------------------
    def sidebar_controls(self):
        with st.sidebar:
            st.subheader("Chat Controls")
            message_count = len([m for m in self.messages if m["role"] != "system"])
            st.metric("Messages", message_count)

            # Clear chat
            if st.button("🗑 Clear Chat", use_container_width=True):
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM chat_history WHERE user_id=? AND domain=?", (self.user_id, self.domain))
                self.conn.commit()
                st.session_state.chat_history[self.user_key] = [{"role": "system", "content": self.assistant_prompt}]
                st.toast("Chat cleared!", icon="🧹")
                st.rerun()

            # Download chat
            self.download_chat()

            # Model & temperature
            self.model = st.selectbox("Model", ["gpt-4o", "gpt-4o-mini"], index=0)
            self.temperature = st.slider("Temperature", 0.0, 2.0, 1.0, 0.1)

    def download_chat(self):
        chat_filename = f"{self.username}_{self.domain}_chat.txt"
        chat_filepath = os.path.join(self.CHAT_DOWNLOAD_DIR, chat_filename)
        with open(chat_filepath, "w", encoding="utf-8") as file:
            for m in self.messages:
                if m["role"] != "system":
                    file.write(f"{m['role'].upper()}:\n{m['content']}\n\n")
        with open(chat_filepath, "rb") as file:
            st.download_button("📥 Download Chat", data=file, file_name=chat_filename, mime="text/plain", use_container_width=True)

    # ------------------- AI ANALYSIS -------------------
    def handle_analysis(self):
        selected_item = None

        if self.domain == "Cybersecurity" and not self.incidents.empty:
            self.analyze_incidents()
        elif self.domain == "IT Operations" and not self.tickets.empty:
            self.analyze_tickets()
        elif self.domain == "Data Science" and not self.datasets.empty:
            self.analyze_datasets()

    def analyze_incidents(self):
        incident_list = self.incidents.to_dict(orient="records")
        idx = st.selectbox("Select incident to analyze:", range(len(incident_list)),
                           format_func=lambda i: f"{incident_list[i]['id']}: {incident_list[i]['incident_type']} - {incident_list[i]['severity']}")
        selected_item = incident_list[idx]

        st.subheader("📋 Incident Details")
        st.write(selected_item)
        if st.button("🤖 Analyze Incident", key="analyze_incident"):
            self.analyze_and_stream("Cybersecurity", incident=selected_item)

    def analyze_tickets(self):
        ticket_list = self.tickets.to_dict(orient="records")
        idx = st.selectbox("Select ticket to analyze:", range(len(ticket_list)),
                           format_func=lambda i: f"{ticket_list[i]['ticket_id']}: {ticket_list[i]['subject']} - {ticket_list[i]['priority']}")
        selected_item = ticket_list[idx]

        st.subheader("📋 Ticket Details")
        st.write(selected_item)
        if st.button("🤖 Analyze Ticket", key="analyze_ticket"):
            self.analyze_and_stream("IT Operations", ticket=selected_item)

    def analyze_datasets(self):
        dataset_list = self.datasets.to_dict(orient="records")
        idx = st.selectbox("Select dataset to analyze:", range(len(dataset_list)),
                           format_func=lambda i: f"{dataset_list[i]['dataset_name']} - {dataset_list[i]['category']}")
        selected_item = dataset_list[idx]

        st.subheader("📋 Dataset Details")
        st.write(selected_item)
        if st.button("🤖 Analyze Dataset", key="analyze_dataset"):
            self.analyze_and_stream("Data Science", dataset=selected_item)

    # ------------------- AI STREAMING -------------------
    def analyze_and_stream(self, domain_name, incident=None, ticket=None, dataset=None):
        # Construct prompt
        if domain_name == "Cybersecurity":
            prompt_text = f"""Analyze this cybersecurity incident:
Type: {incident['incident_type']}
Severity: {incident['severity']}
Description: {incident['description']}
Status: {incident['status']}
Provide root cause, immediate actions, long-term prevention, risk assessment.
"""
        elif domain_name == "IT Operations":
            prompt_text = f"""Analyze this IT ticket:
Ticket ID: {ticket['ticket_id']}
Priority: {ticket['priority']}
Status: {ticket['status']}
Category: {ticket['category']}
Subject: {ticket['subject']}
Description: {ticket['description']}
Provide root cause, actions, optimization, impact assessment.
"""
        else:
            prompt_text = f"""Analyze this dataset:
Name: {dataset['dataset_name']}
Category: {dataset['category']}
Source: {dataset['source']}
Records: {dataset['record_count']}
File Size: {dataset['file_size_mb']}
Provide data quality assessment, insights, recommended visualizations, ML techniques.
"""

        # Append user message
        st.session_state.chat_history[self.user_key].append({"role": "user", "content": prompt_text})
        save_message(self.conn, self.user_id, self.domain, "user", prompt_text)

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=st.session_state.chat_history[self.user_key],
                temperature=self.temperature,
                stream=True
            )

            with st.chat_message("assistant", avatar=self.ASSISTANT_ICON):
                container = st.empty()
                full_reply = ""
                for chunk in completion:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        full_reply += delta.content
                        container.markdown(full_reply + "▌")
                container.markdown(full_reply)

            st.session_state.chat_history[self.user_key].append({"role": "assistant", "content": full_reply})
            save_message(self.conn, self.user_id, self.domain, "assistant", full_reply)

        except APIConnectionError:
            st.error("Failed to connect to OpenAI API.")
        except RateLimitError:
            st.error("Rate limit exceeded. Try again later.")
        except APIStatusError as e:
            st.error(f"OpenAI API error: {e.status_code}")
        except Exception as e:
            st.error(f"Unexpected error: {e}")

    # ------------------- LOGOUT -------------------
    def logout_button(self):
        st.divider()
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.success("Logged out!")
            st.switch_page("Home.py")


# ------------------- RUN -------------------
if __name__ == "__main__":
    WaveAIAnalyzer()
