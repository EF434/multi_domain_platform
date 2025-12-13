# dashboard_utils.py
import streamlit as st
import sqlite3
from pathlib import Path
import os
import sys
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt

# Path setup
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)


# Cybersecurity
from models.security_incident  import IncidentManager

# IT Ops
from models.dataset import DatasetManager
# Data Science
from models.it_ticket import TicketManager
from services.database_manager import DatabaseManager

class CSVLoader:
    """Class to load CSV files into a database in a safe OOP manner."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize with a DatabaseManager instance.
        """
        self.db = db_manager

    def load_csv_data(self, csv_path: str, table_name: str) -> int:
        """
        Load a CSV file into a database table using pandas.
        
        Args:
            csv_path: Path to the CSV file
            table_name: Name of the target table
            
        Returns:
            int: Number of rows loaded
        """
        try:
            # Ensure the file exists
            csv_path = Path(csv_path)
            if not csv_path.exists():
                print(f"⚠️ File '{csv_path}' not found")
                return 0

            # Read CSV
            df = pd.read_csv(csv_path)

            if df.empty:
                print(f"⚠️ CSV '{csv_path}' is empty. No rows loaded.")
                return 0

            # Drop 'id' column if present to avoid conflicts with AUTOINCREMENT
            if "id" in df.columns:
                df = df.drop(columns=["id"])

            # Insert into database
            df.to_sql(name=table_name, con=self.db.conn, if_exists='append', index=False)
            self.db.conn.commit()

            row_count = len(df)
            print(f"✅ Loaded '{table_name}' ({row_count} rows) from '{csv_path}'")
            return row_count

        except Exception as e:
            print(f"⚠️ Failed to load '{table_name}' from '{csv_path}': {e}")
            return 0
        
class DashboardManager:
    """Class to handle all dashboard CRUD actions in OOP style."""

    def __init__(self, db_path: str):
        self.DATA_DIR = os.path.dirname(db_path)
        os.makedirs(self.DATA_DIR, exist_ok=True)
        self.db = DatabaseManager("database/platform.db")
        self.db.connect()

    # ----------------- VIEW RECORDS -----------------
    def view_records(self, table_name: str):
        st.markdown(
            """
            <style>
            .table-header {font: bold 28px "Segoe UI", Roboto, sans-serif; color:#0b3d91; border-bottom:3px solid #ff4b4b; margin-bottom:10px;}
            table {border-collapse:collapse; width:100%;}
            th {background:#0b3d91; color:#fff; padding:8px; text-align:left;}
            td {padding:6px; border-bottom:1px solid #ddd;}
            tr:hover {background:#f1f1f1;}
            </style>
            """,
            unsafe_allow_html=True
        )

        if table_name == "cyber_incidents":
            incident_mgr = IncidentManager(self.db)
            df = incident_mgr.get_all_incidents()
            st.markdown('<div class="table-header">🔒 Cyber Incidents</div>', unsafe_allow_html=True)

        elif table_name == "it_tickets":
            ticket_mgr = TicketManager(self.db)
            df = ticket_mgr.get_all_tickets()
            st.markdown('<div class="table-header">💻 IT Tickets</div>', unsafe_allow_html=True)

        elif table_name == "datasets_metadata":
            dataset_mgr = DatasetManager(self.db)
            df = dataset_mgr.get_all_datasets()
            st.markdown('<div class="table-header">📊 Data Science Datasets</div>', unsafe_allow_html=True)

        else:
            st.error("Unknown table")
            return

        st.dataframe(df, use_container_width=True)

    # ----------------- ADD NEW RECORD -----------------
    def add_new_record(self, table_name: str):
        if table_name == "cyber_incidents":
            self._add_cyber_incident()
        elif table_name == "it_tickets":
            self._add_it_ticket()
        elif table_name == "datasets_metadata":
            self._add_dataset()
        else:
            st.error("Unknown table")

    def _add_cyber_incident(self):
        st.subheader("Add New Cybersecurity Incident")
        with st.form("new_incident"):
            date = st.date_input("Date")
            incident_type = st.selectbox("Incident Type", ["Phishing", "Malware", "DDoS", "Ransomware"])
            severity = st.selectbox("Severity", ["Low", "Medium", "High", "Critical"])
            status = st.selectbox("Status", ["Open", "Investigating", "Resolved", "Closed"])
            description = st.text_area("Description")
            reported_by = st.text_input("Reported by")
            submitted = st.form_submit_button("Add Incident")
            if submitted:
                IncidentManager.insert_incident(self.db.conn, str(date), incident_type, severity, status, description, reported_by)
                st.success("✓ Incident added successfully!")
                st.rerun()

    def _add_it_ticket(self):
        st.subheader("Add New IT Ticket")
        with st.form("add_ticket"):
            ticket_id = st.text_input("Ticket ID")
            priority = st.selectbox("Priority", ["Critical", "High", "Medium", "Low"])
            status = st.selectbox("Status", ["Open", "In Progress", "Resolved", "Closed"])
            category = st.text_input("Category")
            subject = st.text_input("Subject")
            description = st.text_area("Description")
            created_date = st.date_input("Created Date")
            resolved_date = st.date_input("Resolved Date", value=None)
            assigned_to = st.text_input("Assigned To")
            submitted = st.form_submit_button("Add Ticket")
            if submitted:
                TicketManager.insert_ticket(self.db.conn, ticket_id, priority, status, category, subject, description,
                              str(created_date), str(resolved_date), assigned_to)
                st.success("✓ Ticket added successfully!")
                st.rerun()

    def _add_dataset(self):
        st.subheader("Add New Dataset Metadata")
        with st.form("add_dataset_form"):
            dataset_name = st.text_input("Dataset Name")
            category = st.selectbox("Category", ["Threat Intelligence", "Network Logs", "User Data", "Other"])
            source = st.text_input("Source / Origin")
            last_updated = st.date_input("Last Updated")
            record_count = st.number_input("Record Count", min_value=0, step=1)
            file_size_mb = st.number_input("File Size (MB)", min_value=0.0, step=0.01)
            submitted = st.form_submit_button("Add Dataset")
            if submitted:
                try:
                    DatasetManager.insert_dataset(self.db.conn, dataset_name, category, source, str(last_updated), record_count, file_size_mb)
                    st.success(f"✓ Dataset '{dataset_name}' added successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Failed to add dataset: {e}")

    # ----------------- UPDATE / DELETE -----------------
    def update_delete_record(self, table_name: str):
        # Fetch records
        if table_name == "cyber_incidents":
            records = IncidentManager.get_all_incidents(self.db.conn)
            key = "id"
        elif table_name == "it_tickets":
            records = TicketManager.get_all_tickets(self.db.conn)
            key = "ticket_id"
        elif table_name == "datasets_metadata":
            records = DatasetManager.get_all_datasets(self.db.conn)
            key = "dataset_name"
        else:
            st.error("Unknown table name")
            return

        if records.empty:
            st.info("No records available to update or delete.")
            return

        record_list = records.to_dict("records")
        ids = [r[key] for r in record_list]
        selected = st.selectbox(f"Select record ({key})", ids)
        idx = ids.index(selected)
        record = record_list[idx]

        # Form
        with st.form("update_delete_form"):
            updated = {}
            action = st.radio("Action", ["Update", "Delete"])

            for field, value in record.items():
                if field == key:
                    updated[field] = st.text_input(field, value, disabled=True)
                elif field in ["status", "record_count"]:
                    if field == "status":
                        options = ["Open", "In Progress", "Closed", "Resolved", "Investigating"]
                        updated[field] = st.selectbox("Status", options, index=options.index(value))
                    else:  # record_count
                        updated[field] = st.number_input("Record Count", value=int(value))
                else:
                    st.text_input(field, value, disabled=True)

            submit = st.form_submit_button("Submit")

        if submit:
            try:
                if action == "Update":
                    if table_name == "cyber_incidents":
                        IncidentManager.update_incident_status(self.db.conn, selected, updated.get("status"))
                    elif table_name == "it_tickets":
                        TicketManager.update_ticket(self.db.conn, selected, updated.get("status"))
                    elif table_name == "datasets_metadata":
                        DatasetManager.update_dataset(self.db.conn, selected, updated.get("record_count"))
                    st.success("Record updated successfully!")

                elif action == "Delete":
                    if table_name == "cyber_incidents":
                        IncidentManager.delete_incident(self.db.conn, selected)
                    elif table_name == "it_tickets":
                        TicketManager.delete_ticket(self.db.conn, selected)
                    elif table_name == "datasets_metadata":
                        DatasetManager.delete_dataset(self.db.conn, selected)
                    st.success("Record deleted!")

                st.rerun()
            except Exception as e:
                st.error(f"Action failed: {e}")

    # ----------------- Assistant Prompt -----------------
    @staticmethod
    def get_assistant_prompt(domain: str) -> str:
        """Return a domain-specific assistant prompt for GPT."""
        prompts = {
            "Cybersecurity": """
                You are a cybersecurity expert AI assistant.
                - Analyze incidents and threats
                - Perform incident triage and threat intelligence lookup
                - Provide technical guidance using standard references (MITRE ATT&CK, CVE)
                - Explain attack vectors and mitigations, and security best practices
                - Prioritize actionable recommendations
                Tone: Professional, technical
                Format: Clear, structured responses
            """,
            "IT Operations": """
                You are an IT operations specialist AI assistant.
                - Triage and prioritize support tickets
                - Troubleshoot systems, networking, cloud, and databases
                - Provide step-by-step guidance and practical solutions
                - Recommend system improvements and optimizations
                - Explain technical issues clearly
                - Share infrastructure best practices following ITIL principles
                Tone: Professional, technical
                Format: Clear, structured responses
            """,
            "Data Science": """
                You are a Data Science expert AI assistant.
                - Suggest analysis methods and statistical tests
                - Recommend visualizations and explain their use
                - Provide data cleaning and preprocessing strategies
                - Explain ML models and statistical methods
                - Provide Python examples using pandas, sklearn, or other relevant libraries
                - Analyze datasets and provide actionable insights
                Tone: Professional, technical
                Format: Clear, structured responses
            """
        }
        return prompts.get(domain, """
            You are a versatile AI assistant.
            - Provide guidance across various domains
            - Answer questions clearly and accurately
            - Offer practical solutions and recommendations
            Tone: Professional, helpful
            Format: Clear, structured responses
        """)
