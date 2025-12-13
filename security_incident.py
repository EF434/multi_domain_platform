class SecurityIncident:
    """Represents a cybersecurity incident in the platform."""
    def __init__(self, incident_id: int, date: str, incident_type: str, severity: str, status: str, description: str, reported_by: Optional[str] = None):
        self.__id = incident_id
        self.__date = date
        self.__incident_type = incident_type
        self.__severity = severity
        self.__status = status
        self.__description = description
        self.__reported_by = reported_by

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

    def update_status(self, new_status: str) -> None:
        self.__status = new_status

    def get_reported_by(self) -> Optional[str]:
        return self.__reported_by
    
    def get_severity_level(self) -> int:
        """Return an integer severity level (simple example)."""
        mapping = {
        "low": 1,
        "medium": 2,
        "high": 3,
        "critical": 4,
        }
        return mapping.get(self.__severity.lower(), 0)

    def __str__(self) -> str:
        return (f"Incident {self.__id} [{self.__severity.upper()}] - {self.__status}: "
                f"{self.__description} (Reported by: {self.__reported_by})")

# incidents_oop.py
import pandas as pd
import sqlite3
from typing import Optional

class IncidentManager:
    """
    Class to manage cyber incidents in a SQLite database.
    Provides methods for CRUD operations and analytical queries.
    """
    def __init__(self, db_path: str):
        """Initialize IncidentManager with a database connection."""
        self.conn = sqlite3.connect(db_path)

    # -------------------- CRUD Operations --------------------
    def insert_incident(self, date: str, incident_type: str, severity: str,
                        status: str, description: str, reported_by: Optional[str] = None) -> Optional[int]:
        """Insert a new cyber incident into the database."""
        try:
            cursor = self.conn.cursor()
            insert_sql = """
                INSERT INTO cyber_incidents (date, incident_type, severity, status, description, reported_by)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            cursor.execute(insert_sql, (date, incident_type, severity, status, description, reported_by))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"❌ Error inserting incident: {e}")
            return None

    def get_all_incidents(self) -> pd.DataFrame:
        """Retrieve all incidents from the database."""
        try:
            df = pd.read_sql_query("SELECT * FROM cyber_incidents", self.conn)
            print(f"✅ Retrieved {len(df)} incidents from the database.")
            return df
        except Exception as e:
            print(f"❌ Error retrieving incidents: {e}")
            return pd.DataFrame()

    def update_incident_status(self, incident_id: int, new_status: str) -> int:
        """Update the status of an incident."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE cyber_incidents SET status = ? WHERE id = ?",
                (new_status, incident_id)
            )
            self.conn.commit()
            print(f"🔄 Incident {incident_id} updated to status '{new_status}'")
            return cursor.rowcount
        except Exception as e:
            print(f"❌ Failed to update incident {incident_id}: {e}")
            return 0

    def delete_incident(self, incident_id: int) -> int:
        """Delete an incident from the database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM cyber_incidents WHERE id = ?", (incident_id,))
            self.conn.commit()
            print(f"🗑️ Incident {incident_id} deleted successfully.")
            return cursor.rowcount
        except Exception as e:
            print(f"❌ Error deleting incident {incident_id}: {e}")
            return 0

    # -------------------- Analytical Queries --------------------
    def get_incidents_by_type_count(self) -> pd.DataFrame:
        """Count incidents grouped by type."""
        query = """
            SELECT incident_type, COUNT(*) AS count
            FROM cyber_incidents
            GROUP BY incident_type
            ORDER BY count DESC
        """
        return pd.read_sql_query(query, self.conn)

    def get_high_severity_by_status(self) -> pd.DataFrame:
        """Count high severity incidents by status."""
        query = """
            SELECT status, COUNT(*) AS count
            FROM cyber_incidents
            WHERE severity = 'High'
            GROUP BY status
            ORDER BY count DESC
        """
        return pd.read_sql_query(query, self.conn)

    def get_incident_types_with_many_cases(self, min_count: int = 5) -> pd.DataFrame:
        """Find incident types with more than min_count cases."""
        query = """
            SELECT incident_type, COUNT(*) AS count
            FROM cyber_incidents
            GROUP BY incident_type
            HAVING COUNT(*) > ?
            ORDER BY count DESC
        """
        return pd.read_sql_query(query, self.conn, params=(min_count,))

    def get_incident_trend(self) -> pd.DataFrame:
        """Identify incident type trends."""
        query = """
            SELECT incident_type, COUNT(*) AS total_incidents
            FROM cyber_incidents
            GROUP BY incident_type
            ORDER BY total_incidents DESC
        """
        return pd.read_sql_query(query, self.conn)

    def unresolved_incidents_by_type(self) -> pd.DataFrame:
        """Identify unresolved incidents by type."""
        query = """
            SELECT incident_type, COUNT(*) AS unresolved_cases
            FROM cyber_incidents
            WHERE status != 'Resolved'
            GROUP BY incident_type
            ORDER BY unresolved_cases DESC
        """
        return pd.read_sql_query(query, self.conn)

    def get_response_bottleneck(self) -> pd.DataFrame:
        """Calculate average days open for unresolved incidents per type."""
        try:
            query = """
                SELECT 
                    incident_type,
                    AVG(julianday('now') - julianday(date)) AS days_open
                FROM cyber_incidents
                WHERE status IN ('Open', 'Investigating')
                GROUP BY incident_type
                ORDER BY days_open DESC
            """
            return pd.read_sql_query(query, self.conn)
        except Exception as e:
            print(f"❌ Error calculating response bottleneck: {e}")
            return pd.DataFrame()

    # -------------------- Close Connection --------------------
    def close(self):
        """Close the database connection."""
        self.conn.close()
