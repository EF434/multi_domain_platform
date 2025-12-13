class ITTicket:
    """Represents an IT support ticket."""

    def __init__(self, ticket_id: str, priority: str, status: str, category: str,
                 subject: str, description: Optional[str] = None, created_date: Optional[str] = None,
                 resolved_date: Optional[str] = None, assigned_to: Optional[str] = None,
                 created_at: Optional[str] = None):
        
        self.__ticket_id = ticket_id
        self.__priority = priority
        self.__status = status
        self.__category = category
        self.__subject = subject
        self.__description = description
        self.__created_date = created_date
        self.__resolved_date = resolved_date
        self.__assigned_to = assigned_to
        self.__created_at = created_at

    def get_ticket_id(self) -> str:
        return self.__ticket_id

    def get_priority(self) -> str:
        return self.__priority

    def get_status(self) -> str:
        return self.__status

    def get_category(self) -> str:
        return self.__category

    def get_subject(self) -> str:
        return self.__subject

    def get_description(self) -> Optional[str]:
        return self.__description

    def get_created_date(self) -> Optional[str]:
        return self.__created_date

    def get_resolved_date(self) -> Optional[str]:
        return self.__resolved_date

    def get_assigned_to(self) -> Optional[str]:
        return self.__assigned_to

    def get_created_at(self) -> Optional[str]:
        return self.__created_at
    
    def __str__(self) -> str:
        return (f"ITTicket {self.__ticket_id} [{self.__priority}] - {self.__status}\n"
                f"Category: {self.__category}, Subject: {self.__subject}, Assigned to: {self.__assigned_to}\n"
                f"Created: {self.__created_date}, Resolved: {self.__resolved_date}")

# ============================
# tickets_oop.py
import pandas as pd
import sqlite3
from typing import Optional, Tuple

class TicketManager:
    """
    Class to manage IT tickets in a SQLite database.
    Provides methods to insert, retrieve, update, delete, 
    and analyze tickets.
    """
    def __init__(self, db_path: str):
        """Initialize TicketManager with a database connection."""
        self.conn = sqlite3.connect(db_path)

    def insert_ticket(self, ticket_id: str, priority: str, status: str, category: str,
                      subject: str, description: str, created_date: Optional[str] = None,
                      resolved_date: Optional[str] = None, assigned_to: Optional[str] = None) -> Optional[int]:
        """Insert a new IT ticket into the database."""
        try:
            cursor = self.conn.cursor()
            insert_sql = """
                INSERT INTO it_tickets 
                (ticket_id, priority, status, category, subject, description, created_date, resolved_date, assigned_to)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(insert_sql, (ticket_id, priority, status, category, subject,
                                        description, created_date, resolved_date, assigned_to))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"⚠️ Ticket with ID '{ticket_id}' already exists. Skipping...")
            return None
        except sqlite3.Error as e:
            print(f"❌ Error inserting ticket: {e}")
            return None

    def get_all_tickets(self) -> pd.DataFrame:
        """Retrieve all tickets from the database."""
        try:
            df = pd.read_sql_query("SELECT * FROM it_tickets", self.conn)
            print(f"✅ Retrieved {len(df)} tickets from the database.")
            return df
        except Exception as e:
            print(f"❌ Error retrieving tickets: {e}")
            return pd.DataFrame()

    def update_ticket(self, ticket_id: str, new_status: str) -> int:
        """Update the status of a ticket."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE it_tickets SET status = ? WHERE ticket_id = ?",
                (new_status, ticket_id)
            )
            self.conn.commit()
            print(f"🔄 Ticket '{ticket_id}' updated to status '{new_status}'")
            return cursor.rowcount
        except Exception as e:
            print(f"❌ Failed to update ticket '{ticket_id}': {e}")
            return 0

    def delete_ticket(self, ticket_id: str) -> int:
        """Delete a ticket from the database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "DELETE FROM it_tickets WHERE ticket_id = ?",
                (ticket_id,)
            )
            self.conn.commit()
            print(f"🗑️ Ticket '{ticket_id}' deleted successfully.")
            return cursor.rowcount
        except Exception as e:
            print(f"❌ Error deleting ticket '{ticket_id}': {e}")
            return 0

    def get_ticket_trend(self) -> pd.DataFrame:
        """Return daily count of tickets created (for visualization)."""
        df = self.get_all_tickets()
        df['created_date'] = pd.to_datetime(df['created_date'], errors='coerce')
        trend_df = df.groupby(df['created_date'].dt.date).size().reset_index(name='Tickets Created')
        return trend_df

    def get_unresolved_tickets(self) -> pd.DataFrame:
        """Retrieve tickets with no resolved date."""
        query = """
            SELECT * FROM it_tickets
            WHERE resolved_date IS NULL OR resolved_date = ''
            ORDER BY priority DESC
        """
        return pd.read_sql_query(query, self.conn)

    def get_ticket_delays(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Identify staff members or process stages causing the most unresolved tickets.
        Returns:
            staff_df: unresolved tickets by assigned staff
            status_df: unresolved tickets by current status
        """
        staff_query = """
            SELECT assigned_to, COUNT(*) AS unresolved_count
            FROM it_tickets
            WHERE resolved_date IS NULL OR resolved_date = ''
            GROUP BY assigned_to
            ORDER BY unresolved_count DESC
        """
        status_query = """
            SELECT status, COUNT(*) AS unresolved_count
            FROM it_tickets
            WHERE resolved_date IS NULL OR resolved_date = ''
            GROUP BY status
            ORDER BY unresolved_count DESC
        """
        staff_df = pd.read_sql_query(staff_query, self.conn)
        status_df = pd.read_sql_query(status_query, self.conn)
        return staff_df, status_df

    def close(self):
        """Close the database connection."""
        self.conn.close()
