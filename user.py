class User:
    """Represents a user in the Multi-Domain Intelligence Platform."""

    def __init__(self, username: str, password_hash: str, role: str):
        self.__username = username
        self.__password_hash = password_hash
        self.__role = role

    def get_username(self) -> str:
        return self.__username

    def get_role(self) -> str:
        return self.__role

    def verify_password(self, plain_password: str, hasher) -> bool:
        """
        Check if a plain-text password matches this user's hashed password.

        Args:
            plain_password (str): The password to check.
            hasher: An object with a `verify_password(plain, hashed)` method.

        Returns:
            bool: True if the password matches, False otherwise.
        """
        return hasher.verify_password(plain_password, self.__password_hash)

    def __str__(self) -> str:
        return f"User({self.__username}, role={self.__role})"

# ============================
# users_oop.py
import sqlite3
from typing import Optional, Tuple

class UserManager:
    """
    Class to manage users in a SQLite database.
    Provides methods to add, retrieve, and manage user accounts.
    """
    def __init__(self, db_path: str):
        """Initialize UserManager with a database connection."""
        self.conn = sqlite3.connect(db_path)

    def get_user_by_username(self, username: str) -> Optional[Tuple]:
        """
        Retrieve user data by username.
        Returns a tuple of user data or None if not found.
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE LOWER(username) = LOWER(?)",
                (username,)
            )
            return cursor.fetchone()
        except Exception as e:
            print(f"❌ Error retrieving user '{username}': {e}")
            return None

    def insert_user(self, username: str, password_hash: str, role: str = 'user') -> bool:
        """
        Insert a new user into the database.
        Returns True if successful, False otherwise.
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role)
            )
            self.conn.commit()
            return True
        except Exception as e:
            print(f"⚠️ Error inserting user '{username}': {e}")
            return False

    def close(self):
        """Close the database connection."""
        self.conn.close()
