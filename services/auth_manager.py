"""
Name: Emaan Fatima
MISI: M01041173
Course: CST1510 - Programming for Data Communication and Networks
Secure Authentication System 
"""

# ====================
# Required Imports 
# ====================
import bcrypt
import os
import string 
import re 
import time 
import secrets 
from services.database_manager import DatabaseManager
from models.users import User

class SimpleHasher:
    
    # Implement the Password Hashing Function
    def hash_password(self, plain_text_password: str) -> str:
        '''
        Hashes a password using bcrypt with automatic salt generation.

        Args:
        plain_text_password (str): The plaintext password to hash

        Returns:
        str: The hashed password as a UTF-8 string
        '''
        # Encode the password to bytes (bcrypt requires byte strings)
        password_bytes = plain_text_password.encode('utf-8')

        # Generate a salt using bcrypt.gensalt()
        salt = bcrypt.gensalt()

        # Hash the password using bcrypt.hashpw()
        hashed_password = bcrypt.hashpw(password_bytes, salt)

        # Decode the hash back to a string to store in a text file
        return hashed_password.decode('utf-8')

    # Implement the Password Verification Function
    def verify_password(self, plain_text_password: str, hashed_password: str) -> bool:
        '''
        Verifies a plaintext password against a stored bcrypt hash.

        Args:
        plain_text_password (str): The password to verify
        hashed_password (str): The stored hash to check against

        Returns:
        bool: True if the password matches, False otherwise

        '''
        # Encode both the plaintext password and the stored hash to bytes
        password_bytes = plain_text_password.encode('utf-8')
        hashed_password_bytes = hashed_password.encode('utf-8')

        # Use try-except to handle potential errors during verification
        # Use bcrypt.checkpw() to verify the password
        try:
            return bcrypt.checkpw(password_bytes, hashed_password_bytes)
        
        except ValueError:
            print("Error: Invalid hash format.")
            return False
        
        except Exception as e:
            print(f"Error during password verification: {e}")
            return False

class AuthManager:

    def __init__(self, db: DatabaseManager):
        self._db = db
        self._hasher = SimpleHasher()

    # Implement the Registration Function
    def register_user(self, username: str, password: str, role="user") -> tuple[bool, str]:

        if not username:
            return False, "Username cannot be empty"
        
        if self.user_exists(username):
            return False, "Username already exists"

        # Hash the password
        hashed_password = self._hasher.hash_password(password)

        self._db.execute_query(
            "INSERT INTO users (username, password_hash, role) VALUES (?,?,?)",
            (username, hashed_password, role),
        )         
        return True, f"User '{username}' registered successfully"
        

    # Implement the Login Function
    def login_user(self, username: str, password: str) -> tuple[User | None, str]:
        try:
            if not username:
                return None, "User not found"

            row = self._db.fetch_one(
                "SELECT username, password_hash, role FROM users WHERE username = ?",
                (username,)
            )
            
            if row is None:
                return None, "User not found"
            
            username_db, password_hash_db, role_db = row
            if self._hasher.verify_password(password, password_hash_db):
                return User(username_db, password_hash_db, role_db), "Login successful"
            return None, "Incorrect password"
        
        except Exception as e:
            print(f"Error during login: {e}")
            return None, "Please Register"


    def user_exists(self, username: str) -> bool:
        """
        Checks if a username already exists in the database.

        Args:
            username (str): The username to check

        Returns:
            bool: True if user exists, False otherwise
        """
        row = self._db.fetch_one(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        return row is not None
    
    # Implement Input Validation
    def validate_username(self, username: str) -> tuple:
        '''
        Validates username format.
        Args:
        username (str): The username to validate

        Returns:
        tuple: (bool, str) - (is_valid, error_message)
        '''
        # Check for empty username
        if not username:
            return False, "Username cannot be empty."
        
        # Check username length
        if len(username) < 4 or len(username) > 20:
            return False, "Username must be between 4 and 20 characters long."
        
        # Check username pattern by regex (alphanumeric and underscores only)
        if not re.match("^[A-Za-z0-9_]+$", username):
            return False, "Username can only contain letters, numbers, and underscores."
        
        # Check for underscores at start or end
        if username.startswith('_') or username.endswith('_'):
            return False, "Username cannot start or end with an underscore."
        
        # Check if username is entirely numeric
        if username.isdigit() or username.isnumeric():
            return False, "Username cannot be entirely numeric."
        
        # Check for spaces in username
        if username.isspace() or ' ' in username:
            return False, "Username cannot contain spaces."
        
        return True, "Username is valid."

    # Validate entered password
    def validate_password(self, password: str, username: str) -> tuple:
        '''
        Validates password strength.

        Args:
        password (str): The password to validate

        Returns:
        tuple: (bool, str) - (is_valid, error_message)

        '''
        # Check for empty password
        if not password:   
            return False, "Password cannot be empty."
        
        # Check password length
        if len(password) < 6 or len(password) > 50:
            return False, "Password must be between 6 and 50 characters long."

        # Check letters and digits with regex
        if not (re.search(r"[a-z]", password) and re.search(r"[A-Z]", password) and re.search(r"\d", password)):
            return False, "Password must contain at least one uppercase letter, one lowercase letter, and one digit."
        if password.isspace() or ' ' in password:
            return False, "Password cannot contain spaces."
        if username.lower() in password.lower():
            return False, "Password cannot contain your username."
        
        return True, "Password is valid."             


    # Password Strength Indicator
    def check_password_strength(self, password:str):
        '''
    Evaluates password strength.

    Returns:
    str: "Weak", "Medium", or "Strong"
        '''

        # Define weak passwords list
        WEAK_PASSWORDS = ["password", "admin", "welcome", "login", "letmein",
        "iloveyou", "monkey", "dragon", "sunshine", "princess",
        "freedom", "whatever", "trustno1", "hello", "pass",
        "qwerty", "abc123", "123456", "12345678", "12345"]

        # Check against weak passwords
        if password.lower() in WEAK_PASSWORDS:
            return False, f"Weak password ❌: '{password}' commonly used password."
        
        # Check for substrings of weak passwords
        for pwd in WEAK_PASSWORDS:
            if pwd in password.lower():
                return False, f"Weak password ❌: contains commonly used password '{pwd}'."
        
        # Initialize criteria flags
        upper = lower = digit = special_char = False
        symbols = string.punctuation
        
        # Check length
        if len(password) < 8:
            return False, "Password too short. Minimum 8 characters."
    
        if len(password) > 50:
            return False, "Password too long. Maximum 50 characters allowed."
        
        # Evaluate character types
        for char in password:
            if char.isupper():
                upper = True
            elif char.islower():
                lower = True
            elif char.isdigit():
                digit = True
            elif char in symbols:
                special_char = True
            elif char.isspace():
                return False, "Spaces are not allowed in the password."
            
        # Calculate strength points
        strength_points = upper + lower + digit + special_char
        bar = "█" * strength_points + "░" * (4 - strength_points)

        # Display password strength bar
        print("\n" + "-" * 55)
        print(f" Password Strength Indicator: [{bar}]")
        print("-" * 55)

        # Determine strength level
        if strength_points < 3:
            return False, "Weak password ❌: must include uppercase, lowercase, digit, and special character."
        elif strength_points == 3:
            return True, "Moderate password ⚠️: consider adding the missing character type for extra strength."
        else:
            return True, "Strong password ✅: good job!"
        


 

