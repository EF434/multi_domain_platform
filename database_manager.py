import sqlite3
from typing import Any, Iterable, Optional, List, Tuple
from models.schema import create_all_tables  # import schema functions

class DatabaseManager:
    """Handles SQLite database connections and queries."""

    def __init__(self, db_path: str):
        self._db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None

    @property
    def conn(self) -> sqlite3.Connection:
        """Read-only access to the SQLite connection."""
        if self._connection is None:
            self.connect()
        return self._connection
    
    def connect(self) -> None:
        if self._connection is None:
            self._connection = sqlite3.connect(self._db_path)
            create_all_tables(self._connection)  # Ensure tables are created

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    # Corrected execute_query for write operations
    def execute_query(self, sql: str, params: Iterable[Any] = ()) -> None:
        """Execute INSERT, UPDATE, DELETE queries."""
        cur = self.conn.cursor()
        cur.execute(sql, tuple(params))
        self.conn.commit()
        cur.close()  # no need to return cursor

    def fetch_one(self, sql: str, params: Iterable[Any] = ()) -> Optional[Tuple[Any, ...]]:
        cur = self.conn.cursor()
        cur.execute(sql, tuple(params))
        result = cur.fetchone()
        cur.close()
        return result

    def fetch_all(self, sql: str, params: Iterable[Any] = ()) -> List[Tuple[Any, ...]]:
        cur = self.conn.cursor()
        cur.execute(sql, tuple(params))
        results = cur.fetchall()
        cur.close()
        return results
