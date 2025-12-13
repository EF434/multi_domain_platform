# Import necessary modules
import pandas as pd
import sqlite3
from typing import Optional

class Dataset:
    """
    Class to manage datasets in a SQLite database.
    Provides methods to insert, retrieve, update, delete, 
    and analyze datasets.
    """ 
    def __init__(self, dataset_id: int, dataset_name: str, category: str, source: str, last_updated: str,
                 record_count: int, file_size_mb: float, created_at: Optional[str] = None):
        self.__id = dataset_id
        self.__dataset_name = dataset_name
        self.__category = category
        self.__source = source
        self.__last_updated = last_updated
        self.__record_count = record_count
        self.__file_size_mb = file_size_mb
        self.__created_at = created_at

    def get_id(self) -> int:
        return self.__id

    def get_name(self) -> str:
        return self.__dataset_name

    def get_category(self) -> str:
        return self.__category

    def get_source(self) -> str:
        return self.__source

    def get_last_updated(self) -> str:
        return self.__last_updated

    def get_record_count(self) -> int:
        return self.__record_count

    def get_file_size_mb(self) -> float:
        return self.__file_size_mb

    def get_created_at(self) -> Optional[str]:
        return self.__created_at

    def update_record_count(self, new_count: int) -> None:
        """Update the number of records in the dataset."""
        self.__record_count = new_count

    def update_file_size(self, new_size_mb: float) -> None:
        """Update the dataset size in MB."""
        self.__file_size_mb = new_size_mb

    def __str__(self) -> str:
        return (f"Dataset {self.__id}: {self.__name} "
                f"({self.__file_size_mb:.2f} MB, {self.__record_count} records, "
                f"category={self.__category}, source={self.__source}, "
                f"last updated={self.__last_updated})")

# =======================
class DatasetManager:
    """
    Class to provide CRUD fucntion & important  datasets in a SQLite database.
    Provides methods to insert, retrieve, update, delete, 
    and analyze datasets.
    """
    def __init__(self, db_path: str):
        """
        Initialize the DatasetManager with a database connection.
        """
        self.conn = sqlite3.connect(db_path)

    def insert_dataset(self, dataset_name: str, source: str, category: str,
                       last_updated: str, record_count: int, file_size_mb: float,
                       created_at: Optional[str] = None) -> Optional[int]:
        """Insert a new dataset entry into the database."""
        try:
            cursor = self.conn.cursor()
            insert_sql = """
                INSERT INTO datasets_metadata
                (dataset_name, source, category, last_updated, record_count, file_size_mb, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(insert_sql, (dataset_name, source, category, last_updated,
                                        record_count, file_size_mb, created_at))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"⚠️ Dataset '{dataset_name}' already exists. Skipping...")
            return None
        except sqlite3.Error as e:
            print(f"❌ Error inserting dataset: {e}")
            return None

    def get_all_datasets(self) -> pd.DataFrame:
        """Retrieve all datasets from the database."""
        try:
            df = pd.read_sql_query("SELECT * FROM datasets_metadata", self.conn)
            print(f"✅ Retrieved {len(df)} datasets from the database.")
            return df
        except Exception as e:
            print(f"❌ Error retrieving datasets: {e}")
            return pd.DataFrame()

    def update_dataset(self, dataset_name: str, new_count: int) -> int:
        """Update the record_count of a dataset."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE datasets_metadata SET record_count = ? WHERE dataset_name = ?",
                (new_count, dataset_name)
            )
            self.conn.commit()
            print(f"🔄 Dataset '{dataset_name}' record count updated to {new_count}.")
            return cursor.rowcount
        except Exception as e:
            print(f"❌ Failed updating record count for '{dataset_name}': {e}")
            return 0

    def delete_dataset(self, dataset_name: str) -> int:
        """Delete a dataset entry."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "DELETE FROM datasets_metadata WHERE dataset_name = ?",
                (dataset_name,)
            )
            self.conn.commit()
            print(f"🗑️ Dataset '{dataset_name}' deleted successfully.")
            return cursor.rowcount
        except Exception as e:
            print(f"❌ Error deleting dataset '{dataset_name}': {e}")
            return 0

    def get_top_recent_updates(self) -> pd.DataFrame:
        """Retrieve the 3 most recently updated datasets."""
        df = pd.read_sql_query("SELECT * FROM datasets_metadata", self.conn)
        return df.sort_values("last_updated", ascending=False).head(3)

    def display_resource_usage(self) -> pd.DataFrame:
        """Check which datasets use the most storage or have the most rows."""
        query = """
            SELECT dataset_name, record_count, file_size_mb
            FROM datasets_metadata
            ORDER BY file_size_mb DESC, record_count DESC
        """
        return pd.read_sql_query(query, self.conn)

    def list_datasets_by_source(self) -> pd.DataFrame:
        """Count datasets grouped by source."""
        query = """
            SELECT source, COUNT(*) AS dataset_count
            FROM datasets_metadata
            GROUP BY source
            ORDER BY dataset_count DESC
        """
        return pd.read_sql_query(query, self.conn)

    def get_quality_issues(self) -> pd.DataFrame:
        """Return datasets with missing or inconsistent metadata."""
        df = pd.read_sql_query("SELECT * FROM datasets_metadata", self.conn)
        if df.empty:
            return pd.DataFrame()
        return df[df["record_count"].isna() |
                  df["file_size_mb"].isna() |
                  df["category"].isna() |
                  df["source"].isna()]

    def close(self):
        """Close the database connection."""
        self.conn.close()