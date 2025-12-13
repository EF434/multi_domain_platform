"""
Wave AI Assistant - Streamlit Frontend (OOP Version)
Author: Emaan
Description: AI assistant dashboard for different domains (Cybersecurity, IT Operations, Data Science)
             Powered by OpenAI GPT models. Supports chat history, downloading conversations, and clearing chats.
"""

import os
import sys
from pathlib import Path
import streamlit as st
from utils import get_assistant_prompt
from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError

# -------------------- Path Configuration --------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from app.data.db import connect_database, save_message, load_messages
from app.data.users import get_user_by_username


class WaveAIAssistantApp:
    def __init__(self):
        self.client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
        self.DATA_DIR = BASE_DIR / "DATA"
        self.DB_FILE = self.DATA_DIR / "intelligence_platform.db"
        self.CHAT_DOWNLOAD_DIR = self.DATA_DIR / "chat_downloads"
        os.makedirs(self.CHAT_DOWNLOAD_DIR, exist_ok=True)
        self.conn = connect_database(self.DB_FILE)

        self.USER_ICON = "assets/user.png"
        self.ASSISTANT_ICON = "assets/chatbot.png"

        self.username = None
        self.user_id = None
        self.domain = None
        self.assistant_prompt = None
        self.user_key = None

        self.check_session()
        self.fetch_user()
        self.select_domain()
        self.init_chat_history()
        self.render_domain_header()
        self.display_chat_history()
        self.sidebar_controls()
        self.handle_user_input()
        self.logout_button()

    # -------------------- Session/Login Check --------------------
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

    # -------------------- Fetch User --------------------
    def fetch_user(self):
        user = get_user_by_username(self.conn, self.username)
        if user is None:
            st.error(f"User '{self.username}' not found in database. Please login again.")
            st.stop()
        self.user_id = user[0]

    # -------------------- Domain Selection --------------------
    def select_domain(self):
        self.domain = st.sidebar.selectbox("Select Domain", ["Cybersecurity", "IT Operations", "Data Science"])
        self.assistant_prompt = get_assistant_prompt(self.domain)
        self.user_key = f"{self.username}_{self.domain}"

    # -------------------- Initialize Chat History --------------------
    def init_chat_history(self):
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = {}

        if self.user_key not in st.session_state.chat_history:
            messages = load_messages(self.conn, self.user_id, self.domain)
            if not messages or messages[0]["role"] != "system":
                messages.insert(0, {"role": "system", "content": self.assistant_prompt})
            st.session_state.chat_history[self.user_key] = messages

        self.messages = st.session_state.chat_history[self.user_key]

    # -------------------- Domain Header --------------------
    def render_domain_header(self):
        st.markdown(
            f"""
            <div style='font-weight: bold; font-size:28px; text-align:center; 
            color:#0b3d91; border-bottom:3px solid #ff4b4b; margin-top:20px;'>{self.domain} Chatbot
            </div>
            """,
            unsafe_allow_html=True
        )
        st.caption("Powered by GPT-4o")

    # -------------------- Display Chat History --------------------
    def display_chat_history(self):
        with st.expander("📜 Previous Chat History", expanded=False):
            for message in self.messages:
                if message["role"] != "system":
                    avatar = self.USER_ICON if message["role"] == "user" else self.ASSISTANT_ICON
                    with st.chat_message(message["role"], avatar=avatar):
                        st.markdown(message["content"])

    # -------------------- Sidebar Controls --------------------
    def sidebar_controls(self):
        with st.sidebar:
            st.subheader("Chat Controls")

            # Message count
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
            self.download_chat_button()

            # Model & temperature
            self.model = st.selectbox("Model", ["gpt-4o", "gpt-4o-mini"], index=0)
            self.temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=1.0, step=0.1,
                                         help="Higher values make output more random")

    # -------------------- Download Chat --------------------
    def download_chat_button(self):
        chat_filename = f"{self.username}_{self.domain}_chat.txt"
        chat_filepath = os.path.join(self.CHAT_DOWNLOAD_DIR, chat_filename)

        with open(chat_filepath, "w", encoding="utf-8") as file:
            for m in self.messages:
                if m["role"] != "system":
                    file.write(f"{m['role'].upper()}:\n{m['content']}\n\n")

        with open(chat_filepath, "rb") as file:
            st.download_button(
                label="📥 Download Chat",
                data=file,
                file_name=chat_filename,
                mime="text/plain",
                use_container_width=True
            )

    # -------------------- User Input --------------------
    def handle_user_input(self):
        prompt = st.chat_input(f"Ask about {self.domain.lower()}...")
        if not prompt:
            return

        with st.chat_message("user", avatar=self.USER_ICON):
            st.markdown(prompt)

        # Save user message
        st.session_state.chat_history[self.user_key].append({"role": "user", "content": prompt})
        save_message(self.conn, self.user_id, self.domain, "user", prompt)

        # Generate assistant response
        self.generate_assistant_response()

    # -------------------- Assistant Response --------------------
    def generate_assistant_response(self):
        try:
            with st.spinner("Thinking..."):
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

                # Save assistant message
                st.session_state.chat_history[self.user_key].append({"role": "assistant", "content": full_reply})
                save_message(self.conn, self.user_id, self.domain, "assistant", full_reply)

        except APIConnectionError:
            st.error("Failed to connect to OpenAI API. Check your internet connection.")
        except RateLimitError:
            st.error("Rate limit exceeded. Please wait and try again later.")
        except APIStatusError as e:
            st.error(f"OpenAI API returned an error: {e.status_code}")
            st.write(e.response)
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")

    # -------------------- Logout --------------------
    def logout_button(self):
        st.divider()
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.success("Logged out!")
            st.switch_page("Home.py")


# -------------------- Run App --------------------
if __name__ == "__main__":
    st.set_page_config(page_title="Wave - AI Assistant", layout="wide", page_icon="assets/logo.png")
    WaveAIAssistantApp()
