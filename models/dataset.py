"""
datasets.py 
Name: Emaan Fatima
MISIS: M01041173
"""

# ======================
# Import required modules
# ======================
from services.database_manager import DatabaseManager
import pandas as pd
import sqlite3

# =====================
# Create Dataset Class
# =====================
class Dataset:
    """Represents a data science dataset in the platform."""
 
    def __init__(self, dataset_id: int = None, name: str = "", source: str = "",
                 category: str = "", last_updated: str = "", record_count: int = 0,
                 file_size_mb: float = 0.0, db: DatabaseManager = None):
        
        self.__id = dataset_id
        self.__name = name
        self.__source = source
        self.__category = category
        self.__last_updated = last_updated
        self.__record_count = record_count
        self.__file_size_mb = file_size_mb
        self.__db = db  

    # Create Required Methods
    def get_id(self) -> int:
        return self.__id

    def get_name(self) -> str:
        return self.__name

    def get_source(self) -> str:
        return self.__source

    def get_category(self) -> str:
        return self.__category

    def get_last_updated(self) -> str:
        return self.__last_updated

    def get_record_count(self) -> int:
        return self.__record_count

    def get_file_size_mb(self) -> float:
        return self.__file_size_mb

    # Reurn information about dataset
    def __str__(self) -> str:
        return (f"Dataset {self.__id}: {self.__name} ({self.__file_size_mb:.2f} MB, "
                f"{self.__record_count} rows, source={self.__source})")
    
    
    def insert_dataset(self, dataset_name, source, category, last_updated,
                    record_count, file_size_mb, created_at=None):
        """
        Insert a new dataset entry into the database.

        Args:
            conn: Database connection
            dataset_name: TEXT NOT NULL
            category: TEXT (e.g., 'Threat Intelligence', 'Network Logs')
            source: TEXT (origin of the dataset)
            last_updated: TEXT (format: YYYY-MM-DD)
            record_count: INTEGER
            file_size_mb: REAL
            created_at: TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        Returns:
            int: ID of inserted record or None on failure
        """
        try:
            cursor = self.__db.conn.cursor()

            # Perform SQL Query to insert incident
            insert_sql = """
            INSERT INTO datasets_metadata
            (dataset_name, source, category, last_updated, record_count, file_size_mb, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """

            # Execute the query
            cursor.execute(insert_sql, (
                dataset_name, source, category, last_updated,
                record_count, file_size_mb, created_at
            ))
            self.__db.conn.commit()

            # return row count
            return cursor.lastrowid

        # Perform error-handling
        except sqlite3.IntegrityError:
            print(f"⚠️ Dataset '{dataset_name}' already exists. Skipping...")
            return None

        except sqlite3.Error as e:
            print(f"❌ Error inserting dataset: {e}")
            return None

    # ========================================
    # Retrieve all datasets from the database
    # ========================================
    def get_all_datasets(self):
        """
        Get all datasets from the database.

        Returns:
            All incidents
        """
        # Perform SQL Query to retrieve all records
        try:
            df = pd.read_sql_query("SELECT * FROM datasets_metadata", self.__db.conn)
            print(f"✅ Retrieved {len(df)} datasets from the database.")
            return df
        
        # Perform error-handling
        except Exception as e:
            print(f"Error retrieving datasets: {e}")
            return pd.DataFrame()

    # ===========================
    # Update the record count
    # ===========================
    def update_dataset(self, dataset_name, new_count):
        """
        Update the record_count field of a dataset.
        """
        try:
            # Perform SQL Query
            cursor = self.__db.conn.cursor()
            cursor.execute(
                "UPDATE datasets_metadata SET record_count = ? WHERE dataset_name = ?",
                (new_count, dataset_name)
            )
            self.__db.conn.commit()

            # Return, Display message
            print(f"🔄 Dataset '{dataset_name}' record count updated to {new_count}.")
            return cursor.rowcount

        # Error Handling
        except Exception as e:
            print(f"❌ Failed updating record count for '{dataset_name}': {e}")
            return 0

    # =======================
    # Delete a dataset
    # =======================
    def delete_dataset(self, dataset_name):
        """
        Delete a dataset entry.
        """
        try:
            # Perform SQL Query
            cursor = self.__db.conn.cursor()
            cursor.execute(
                "DELETE FROM datasets_metadata WHERE dataset_name = ?",
                (dataset_name,)
            )
            self.__db.conn.commit()

            print(f"🗑️ Dataset '{dataset_name}' deleted successfully.")
            return cursor.rowcount

        # Perform error-handling
        except Exception as e:
            print(f"❌ Error deleting dataset '{dataset_name}': {e}")
            return 0


    # ================================
    # Check dataset resource usage
    # ================================
    def display_resource_usage(self):
        """
        Check which datasets use the most storage or have the most rows.
        """
        # Perform SQL Query
        insert_sql = """
        SELECT dataset_name, record_count, file_size_mb
        FROM datasets_metadata
        ORDER BY file_size_mb DESC, record_count DESC
        """
        df = pd.read_sql_query(insert_sql, self.__db.conn)
        return df

    # ================================
    # Analyze source dependency
    # ================================

    def list_datasets_by_source(self):
        """
        Count datasets grouped by source to see which sources contribute the most.
        """
        # Perform SQL Query
        insert_sql = """
            SELECT source, COUNT(*) AS dataset_count
            FROM datasets_metadata
            GROUP BY source
            ORDER BY dataset_count DESC
        """
        df = pd.read_sql_query(insert_sql, self.__db.conn)
        return df

