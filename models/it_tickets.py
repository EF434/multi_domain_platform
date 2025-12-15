"""
tickets.py 
Name: Emaan Fatima
MISIS: M01041173
"""

# ===========================
# Import required modules
# ===========================
import pandas as pd
import sqlite3
from services.database_manager import DatabaseManager

# ==========================
# Create Tickets Class
# ==========================
class ITTicket:
    """Represents an IT support ticket."""

    def __init__(self, ticket_id: str = "", priority: str = "", status: str = "",
                 category: str = "", subject: str = "", description: str = "",
                 created_date: str = None, resolved_date: str = None,
                 assigned_to: str = None, db: DatabaseManager = None):
        self.__ticket_id = ticket_id
        self.__priority = priority
        self.__status = status
        self.__category = category
        self.__subject = subject
        self.__description = description
        self.__created_date = created_date
        self.__resolved_date = resolved_date
        self.__assigned_to = assigned_to
        self.__db = db  # Private database connection

    # -------------------
    # Getters and setters
    # -------------------
    def get_id(self) -> str:
        return self.__id

    def get_status(self) -> str:
        return self.__status

    def get_priority(self) -> str:
        return self.__priority

    def get_assigned_to(self) -> str:
        return self.__assigned_to

    def assign_to(self, staff: str) -> None:
        """Assign the ticket to a staff member."""
        self.__assigned_to = staff

    def close_ticket(self) -> None:
        """Mark ticket as closed."""
        self.__status = "Closed"

    def __str__(self):
        return (f"Ticket {self.__ticket_id}: {self.__subject} "
            f"[{self.__priority}] – {self.__status} "
            f"(assigned to: {self.__assigned_to})")
  

    def insert_ticket(self):
        """
        Insert a new IT ticket into the database.


        Args:
            conn: Database connection
            ticket_id: Unique ID for ticket (TEXT)
            priority: Priority level (e.g. High, Medium)
            status: Current status (e.g. Pending, Closed)
            category: Type of issue ( Technica, Billing, Refund etc.)
            subject: Short title 
            description: Long ticket message
            created_date: Ticket created date 
            resolved_date: Ticket resolved date (optional)
            assigned_to: Support team category  

        Returns:
            int: ID of the inserted ticket
        """
        try:
            # Get cursor
            cursor = self.__db.conn.cursor()
            # Write INSERT SQL query
            insert_sql = """
            INSERT INTO it_tickets 
            (ticket_id, priority, status, category, subject, description, created_date, resolved_date, assigned_to)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            # Execute and commit  
            cursor.execute(insert_sql, (
            self.__ticket_id,
            self.__priority,
            self.__status,
            self.__category,
            self.__subject,
            self.__description,
            self.__created_date,
            self.__resolved_date,
            self.__assigned_to
        ))
            self.__db.conn.commit()

            # Return cursor.lastrowid (return row)
            return cursor.lastrowid

        # Perform error-handling
        except sqlite3.IntegrityError:
            print(f"⚠️ Ticket already exists. Skipping...")
            return None

        except sqlite3.Error as e:
            print(f"Error inserting IT ticket: {e}")
            return None

    # =====================================
    # 🌟 Retrieve all tickets from the database 
    # =====================================
    def get_all_tickets(self):
        """
        Get all tickets from the database.
        
        TODO: Implement using pandas.read_sql_query()
        
        Returns:
            pandas.DataFrame: All tickets
        """
        # TODO: Use pd.read_sql_query("SELECT * FROM it_tickets", conn)
        try:
            df = pd.read_sql_query("SELECT * FROM it_tickets", self.__db.conn)
            print(f"✅ Retrieved {len(df)} tickets from the database.")
            return df
        except Exception as e:
            print(f"Error retrieving tickets: {e}")
            return pd.DataFrame()

    # =====================================
    def update_ticket(self, ticket_id, new_status):
        """
        Update the status of a ticket.

        TODO: Implement UPDATE operation.
        """

        # Error hadling to prevent crashes  
        try:
            # Get cursor
            cursor = self.__db.conn.cursor()

            # Execute and commit
            cursor.execute(
                "UPDATE it_tickets SET status = ? WHERE ticket_id = ?",
                (new_status, ticket_id)
            )
            self.__db.conn.commit()

            print(f"✅ Ticket '{ticket_id}' updated to status '{new_status}'")
    
            # Return cursor.rowcount
            return cursor.rowcount

        except Exception as e:
            print(f"❌ Failed to update ticket '{ticket_id}': {e}")
            return 0


    # =====================================
    def delete_ticket(self, ticket_id):
        """
        Delete a ticket from the database.
        """
        try:
            # Get cursor
            cursor = self.__db.conn.cursor()

            # Execute and commit
            cursor.execute(
                "DELETE FROM it_tickets WHERE ticket_id = ?",
                (ticket_id,)
            )
            self.__db.conn.commit()

            # return row count
            return cursor.rowcount

        except Exception as e:
            print(f"❌ Error deleting ticket '{ticket_id}': {e}")
            return 0
        
    # =====================================
    def get_ticket_trend(self):
        """
        Return daily count of tickets created (for line chart visualization)
        """
        df = self.get_all_tickets()
        df['created_date'] = pd.to_datetime(df['created_date'], errors='coerce')
        trend_df = df.groupby(df['created_date'].dt.date).size().reset_index(name='Tickets Created')
        return trend_df


    # =====================================
    # Staff or process causing ticket delays
    # =====================================
    def get_ticket_delays(self):
        """
        Identify staff members or process stages causing the most unresolved tickets.
        Shows counts of unresolved tickets by assigned staff and status.
        """
        # Count unresolved tickets by assigned staff
        staff_query = """
            SELECT assigned_to, COUNT(*) AS unresolved_count
            FROM it_tickets
            WHERE resolved_date IS NULL OR resolved_date = ''
            GROUP BY assigned_to
            ORDER BY unresolved_count DESC
        """
        staff_df = pd.read_sql_query(staff_query, self.__db.conn)

        # Count unresolved tickets by current status (process stage)
        status_query = """
            SELECT status, COUNT(*) AS unresolved_count
            FROM it_tickets
            WHERE resolved_date IS NULL OR resolved_date = ''
            GROUP BY status
            ORDER BY unresolved_count DESC
        """
        status_df = pd.read_sql_query(status_query, self.__db.conn)

        return staff_df, status_df
