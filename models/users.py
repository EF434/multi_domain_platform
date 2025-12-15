"""
users.py 
Name: Emaan Fatima
MISIS: M01041173
"""

# ====================
# Required Imports 
# ====================
import bcrypt
from services.database_manager import DatabaseManager

# ====================
# Create User Class
# ====================

class User:
    """Represents a user in the Multi-Domain Intelligence Platform.
    """

    def __init__(self, username: str, db: DatabaseManager, password_hash: str = None, role: str = None):
        """
        Initialize a User instance. Provide password hash and role 
        DatabaseManager instance is also created to perform database operations.
        """
        self.__username = username
        self.__password_hash = password_hash
        self.__role = role
        self.__db = db 

    def get_username(self) -> str:
        """
        Get the username
        """
        return self.__username

    def get_role(self) -> str:
        """
        Retrieve the user's role from the database.

        Return:
           Role of the user if found, else return None.
        """
        try:
            # Get role from users table
            row = self.__db.fetch_one(
                "SELECT role FROM users WHERE LOWER(username) = LOWER(?)",
                (self.__username,)
            )

            # Check if user not found
            if row:
                self.__role = row[0]
                return self.__role
            return None
        
        # Perform Error Handling
        except Exception as e:
            print(f"❌ Error fetching role for '{self.__username}': {e}")
            return None

    def verify_password(self, plain_password: str) -> bool:
        """
        Check if plain-text password matches the user's hash.

        Return:
          True if password matches, else return False.
        """
        try:
            if self.__password_hash is None:

                # Find hashed password from database 
                row = self.__db.fetch_one(
                    "SELECT password_hash FROM users WHERE LOWER(username) = LOWER(?)",
                    (self.__username,)
                )

                # Check if user not found
                if row is None:
                    return False
                self.__password_hash = row[0]

            # Perform Hashing
            return bcrypt.checkpw(plain_password.encode("utf-8"),self.__password_hash.encode("utf-8"))
        
        # Error Handling 
        except Exception as e:
            print(f"❌ Error verifying password for '{self.__username}': {e}")
            return False

    # Display username and role 
    def __str__(self) -> str:
        return f"User({self.__username}, role={self.__role})"
