import sqlite3
from pathlib import Path
import pandas as pd
from typing import Optional, List, Tuple, Any, Iterable


class DatabaseManager:
    """Handles SQLite database connections and queries."""

    def __init__(self, db_path: str):
        self._db_path = db_path
        self._connection: sqlite3.Connection | None = None
        self.conn: sqlite3.Connection | None = None

    def connect(self) -> sqlite3.Connection:
        if self._connection is None:
            self._connection = sqlite3.connect(self._db_path, check_same_thread=False)
            self.conn = self._connection  
        return self._connection
    
    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    # Corrected execute_query for write operations
    def execute_query(self, sql: str, params: Iterable[Any] = ()) -> None:
        """Execute INSERT, UPDATE, DELETE queries."""
        if self._connection is None:
            self.connect()

        cur = self._connection.cursor()
        cur.execute(sql, tuple(params))
        self._connection.commit()
        return cur

    def fetch_one(self, sql: str, params: Iterable[Any] = ()) -> Optional[Tuple[Any, ...]]:
        if self._connection is None:
            self.connect()
        cur = self._connection.cursor()
        cur.execute(sql, tuple(params))
        return cur.fetchone()

    def fetch_all(self, sql: str, params: Iterable[Any] = ()) -> List[Tuple[Any, ...]]:
        if self._connection is None:
            self.connect()
        cur = self._connection.cursor()
        cur.execute(sql, tuple(params))
        return cur.fetchall()

    
    # --------------------------------------
    # Function to create 'users' table
    # --------------------------------------

    def create_users_table(self):
        """
        Create the users table if it doesn't exist.

        Args:
            conn: Database connection object
        """

        # SQL statement to create users table
        self.execute_query("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
    # --------------------------------------------
    # Function to create 'cyber_incidents' table
    # --------------------------------------------

    def create_cyber_incidents_table(self):
        """
        Create the cyber_incidents table.
        
        Required columns:
        - id: INTEGER PRIMARY KEY AUTOINCREMENT
        - date: TEXT (format: YYYY-MM-DD)
        - incident_type: TEXT (e.g., 'Phishing', 'Malware', 'DDoS')
        - severity: TEXT (e.g., 'Critical', 'High', 'Medium', 'Low')
        - status: TEXT (e.g., 'Open', 'Investigating', 'Resolved', 'Closed')
        - description: TEXT
        - reported_by: TEXT (username of reporter)
        - created_at: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        """
        
        # SQL statement to create 'cyber_incidents' table
        # Write CREATE TABLE IF NOT EXISTS SQL statement
        self.execute_query("""
                CREATE TABLE IF NOT EXISTS cyber_incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                incident_type TEXT,
                severity TEXT,
                status TEXT,
                description TEXT,
                reported_by TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

    
    # ------------------------------------------------------------------------
    # Function to create 'datasets_metadata' table
    # -----------------------------------------------------------------------

    def create_datasets_metadata_table(self):
        """
        Create the datasets_metadata table.
        
        Required columns:
        - id: INTEGER PRIMARY KEY AUTOINCREMENT
        - dataset_name: TEXT NOT NULL
        - category: TEXT (e.g., 'Threat Intelligence', 'Network Logs')
        - source: TEXT (origin of the dataset)
        - last_updated: TEXT (format: YYYY-MM-DD)
        - record_count: INTEGER
        - file_size_mb: REAL
        - created_at: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        """

        # SQL statement to create 'datasets_metadata' table
        self.execute_query("""
                CREATE TABLE IF NOT EXISTS datasets_metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_name TEXT NOT NULL,
                category TEXT,
                source TEXT,
                last_updated TEXT,
                record_count INTEGER,
                file_size_mb REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP   
        )
        """ )
        

    # ------------------------------------
    # Function to create it_tickets table
    # ------------------------------------
    def create_it_tickets_table(self):
        """
        Create the it_tickets table if it doesn't exist.
        
        Required columns:
        - id: INTEGER PRIMARY KEY AUTOINCREMENT
        - ticket_id: TEXT UNIQUE NOT NULL
        - priority: TEXT (e.g., 'Critical', 'High', 'Medium', 'Low')
        - status: TEXT (e.g., 'Open', 'In Progress', 'Resolved', 'Closed')
        - category: TEXT (e.g., 'Hardware', 'Software', 'Network')
        - subject: TEXT NOT NULL
        - description: TEXT
        - created_date: TEXT (format: YYYY-MM-DD)
        - resolved_date: TEXT
        - assigned_to: TEXT
        - created_at: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        """

        # SQL statement to create 'it_tickets' table
        self.execute_query("""
                    CREATE TABLE IF NOT EXISTS it_tickets (  
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id TEXT UNIQUE NOT NULL,
                    priority TEXT,
                    status TEXT,
                    category TEXT,
                    subject TEXT NOT NULL,
                    description TEXT,
                    created_date TEXT,
                    resolved_date TEXT,
                    assigned_to TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """ )                 


    # --------------------
    # Create all tables 
    # --------------------

    def create_all_tables(self):
        """
        Create all four tables in the database.

        Args:
            conn: Database connection object
        """

        # Call functions of every table
        self.create_users_table()
        self.create_cyber_incidents_table()
        self.create_datasets_metadata_table()
        self.create_it_tickets_table()

    def load_csv_into_table(self, csv_path: str, table_name: str) -> int:
        """
        Load a CSV file into a database table.
        Skips duplicates and handles missing 'id' column.

        Args:
            csv_path: Path to CSV file
            table_name: Target table name

        Returns:
            Number of rows loaded

        Note:
        The concepts in the below code were learned from AI as errors were being produced
        """
        conn = self.connect()
        try:

            # Drop id, prevent duplicates
            df = pd.read_csv(csv_path)
            if "id" in df.columns:
                df = df.drop(columns=["id"])

            for _, row in df.iterrows():
                placeholders = ','.join(['?'] * len(row))
                sql = f"INSERT OR IGNORE INTO {table_name} ({','.join(row.index)}) VALUES ({placeholders})"
                conn.execute(sql, tuple(row))
            conn.commit()
            
            # Display message
            print(f"✅ Loaded {len(df)} rows into '{table_name}'.")
            return len(df)
        
        # Perform Error-handling
        except Exception as e:
            print(f"⚠️ Error loading '{table_name}': {e}")
            return 0

