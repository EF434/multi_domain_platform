"""
incidents.py 
Name: Emaan Fatima
MISIS: M01041173
"""

# ========================
# Import required modules
# ========================
import pandas as pd
import sqlite3
from services.database_manager import DatabaseManager

# =============================
# Create Security Incident Class
# =============================

class SecurityIncident:
    """Represents a cybersecurity incident in the platform."""

    def __init__(self, incident_id: int = None, date: str = None, incident_type: str = None,
                 severity: str = None, status: str = None, description: str = None,
                 db: DatabaseManager = None, reported_by: str = None):
        
        self.__id = incident_id
        self.__date = date
        self.__incident_type = incident_type
        self.__severity = severity
        self.__status = status
        self.__description = description
        self.__reported_by = reported_by
        self.__db = db # Create Database Connection

    # Create Required Methods
    def get_id(self) -> int:
        return self.__id

    def get_date(self) -> str:
        return self.__date

    def get_incident_type(self) -> str:
        return self.__incident_type

    def get_severity(self) -> str:
        return self.__severity

    def get_status(self) -> str:
        return self.__status

    def get_description(self) -> str:
        return self.__description

    def get_reported_by(self) -> str:
        return self.__reported_by

    
    # Create setters, allowing private attributes access across classes 
    def set_date(self, date: str):
        self.__date = date

    def set_incident_type(self, itype: str): 
        self.__incident_type = itype

    def set_severity(self, sev: str): 
        self.__severity = sev

    def set_status(self, status: str): 
        self.__status = status

    def set_description(self, desc: str):
        self.__description = desc

    def set_reported_by(self, reporter: str):
        self.__reported_by = reporter

    # Helper method to update status in database
    def update_status_by_id(self, incident_id: int, status: str):
        self.__id = incident_id
        self.__status = status
        return self.update_incident()



    # =======================================  
    # Retrieve all incidents from the database
    # ======================================= 
    def get_all_incidents(self):
        sql_query = "SELECT * FROM cyber_incidents ORDER BY id ASC"
        return pd.read_sql_query(sql_query, self.__db.conn)
        
        
    # ===================================
    # Insert data in incident
    # ===================================
    def insert_incident(self) -> int:
        """
        Insert a new cyber incident into the database.

        Returns id of the inserted incident
        """
        try:
            # Get cursor 
            cursor = self.__db.conn.cursor()

            # Execute SQL Query
            cursor.execute(
            """
            INSERT INTO cyber_incidents 
            (date, incident_type, severity, status, description, reported_by)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (self.__date, self.__incident_type, self.__severity,
             self.__status, self.__description, self.__reported_by)
        )
            
            # Commit changes to the database
            self.__db.conn.commit()

            # Return rows
            self.__id = cursor.lastrowid
            return self.__id

    
        # Perform error-handling 
        except sqlite3.Error as e:
            print(f"Error inserting incident: {e}")
            return None

    # ===================================
    # Update data in incident
    # ===================================
    def update_incident(self):
        """
        Update the current incident in the database via its ID.
        """
        try:
            # Execute SQL Query
            sql_query = """
                UPDATE cyber_incidents
                SET date = ?, incident_type = ?, severity = ?, status = ?, description = ?, reported_by = ?
                WHERE id = ?
            """
            cursor = self.__db.conn.cursor()
            cursor.execute(sql_query, (
                self.__date,
                self.__incident_type,
                self.__severity,
                self.__status,
                self.__description,
                self.__reported_by,
                self.__id
            ))

            # Commit changes to the database
            self.__db.conn.commit()

            # Return updates rows
            return cursor.rowcount
        
        # Perform error-handling 
        except sqlite3.Error as e:
            print(f"Error updating incident: {e}")
            return None

    
    # ===================================
    # Delete an incident from the database
    # ===================================
    def delete_incident(self, incident_id: int) -> int:
        cursor = self.__db.conn.cursor()
        cursor.execute("DELETE FROM cyber_incidents WHERE id = ?", (incident_id,))
        self.__db.conn.commit()
        return cursor.rowcount


    # ===================================  
    # Count incidents by type
    # ===================================
    def get_incidents_by_type_count(self):
        """
        Count incidents by type.
        Uses: SELECT, FROM, GROUP BY, ORDER BY
        """
        query = """
        SELECT incident_type, COUNT(*) as count
        FROM cyber_incidents
        GROUP BY incident_type
        ORDER BY count ASC
        """
        df = pd.read_sql_query(query, self.__db.conn)
        return df

    # ===================================
    # Count high severity incidents by status
    # ===================================
    def get_high_severity_by_status(self):
        """
        Count high severity incidents by status.
        Uses: SELECT, FROM, WHERE, GROUP BY, ORDER BY
        """
        query = """
        SELECT status, COUNT(*) as count
        FROM cyber_incidents
        WHERE severity = 'High'
        GROUP BY status
        ORDER BY count ASC
        """
        df = pd.read_sql_query(query, self.__db.conn)
        return df


    # ===================================
    # Identify trends in incident types
    # ===================================
    def get_incident_trend(self):
        """
        Identify incident type trends.
        Uses: SELECT, FROM, GROUP BY, ORDER BY
        """
        query = """
        SELECT incident_type, COUNT(*) AS total_incidents
        FROM cyber_incidents
        GROUP BY incident_type
        ORDER BY total_incidents ASC
        """
        df = pd.read_sql_query(query, self.__db.conn)
        return df

    # ===================================
    # Identify unresolved incidents by type
    # ===================================
    def unresolved_incidents_by_type(self):
        """
        Identify which incident type has the most unresolved cases.
        Uses: SELECT, FROM, WHERE, GROUP BY, ORDER BY
        """
        query = """
        SELECT incident_type, COUNT(*) AS unresolved_cases
        FROM cyber_incidents
        WHERE status != 'Resolved'
        GROUP BY incident_type
        ORDER BY unresolved_cases ASC
        """
        df = pd.read_sql_query(query, self.__db.conn)
        return df




 
