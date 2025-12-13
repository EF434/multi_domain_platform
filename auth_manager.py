import bcrypt
import os
import re
import string
import time
import secrets
from pathlib import Path
from typing import Optional, Tuple
from models.user import User
from services.database_manager import DatabaseManager


class Password_Hasher:
    """Handles password hashing and verification using bcrypt."""

    def hash_password(self, plain_text_password: str) -> Optional[str]:
        """
        Hash a plaintext password using bcrypt with automatic salt generation.

        Args:
            plain_text_password (str): The password to hash.

        Returns:
             Optional[str]: The hashed password if successful, otherwise None.
        """
        try:
            password_bytes = plain_text_password.encode("utf-8")
            salt = bcrypt.gensalt()
            hashed_password = bcrypt.hashpw(password_bytes, salt)
            return hashed_password.decode("utf-8")

        except Exception as e:
            print(f"❌ Error hashing password: {e}")
            return None

    def verify_password(self, plain_text_password: str, hashed_password: str) -> bool:
        """
        Verify a plaintext password against a stored bcrypt hash.

        Args:
            plain_text_password (str): The password to verify.
            hashed_password (str): The stored hashed password.

        Returns:
            bool: True if the password matches, False otherwise.
        """
        try:
            password_bytes = plain_text_password.encode("utf-8")
            hashed_bytes = hashed_password.encode("utf-8")
            return bcrypt.checkpw(password_bytes, hashed_bytes)

        except ValueError:
            print("❌ Error: Invalid hash format.")
            return False

        except Exception as e:
            print(f"❌ Error verifying password: {e}")
            return False

# ------------------- Validator -------------------
class PasswordValidator:
    """Handles username/password validation and password strength checks."""

    # Define weak passwords list

    WEAK_PASSWORDS = ["password", "admin", "welcome", "login", "letmein",
    "iloveyou", "monkey", "dragon", "sunshine", "princess",
    "freedom", "whatever", "trustno1", "hello", "pass",
    "qwerty", "abc123", "123456", "12345678", "12345"]

    def validate_username(self, username: str) -> Tuple[bool, str]:
        """Validate username based on defined criteria."""
        if not username:
            return False, "Username cannot be empty."
        if len(username) < 4 or len(username) > 20:
            return False, "Username length must be between 4 and 20 characters."
        if not re.match("^[A-Za-z0-9_]+$", username):
            return False, "Username can only contain letters, digits, and underscores."
        if username.startswith("_") or username.endswith("_"):
            return False, "Username cannot start or end with an underscore."
        if username.isdigit():
            return False, "Username cannot be entirely numeric."
        if " " in username:
            return False, "Username cannot contain spaces."
        return True, "Valid username."
    
    def validate_password(self, password: str, username: str) -> Tuple[bool, str]:
        """Validate password based on defined criteria."""
        if not password:
            return False, "Password cannot be empty."
        if len(password) < 6 or len(password) > 50:
            return False, "Password length must be between 6 and 50 characters."
        if not (re.search(r"[a-z]", password) and re.search(r"[A-Z]", password) and re.search(r"\d", password)):
            return False, "Password must include uppercase, lowercase letters, and digits."
        if " " in password:
            return False, "Password cannot contain spaces."
        if username.lower() in password.lower():
            return False, "Password cannot contain the username."
        return True, "Valid password."
    
    def check_password_strength(self, password: str) -> Tuple[bool, str]:
        """Check the strength of the password."""
        upper = lower = digit = special_char = False
        for char in password:
            if char.isupper():
                upper = True
            elif char.islower():
                lower = True
            elif char.isdigit():
                digit = True
            elif char in string.punctuation:
                special_char = True

        # Calculate strength points
        strength_points = upper + lower + digit + special_char
        bar = "█" * strength_points + "░" * (4 - strength_points)

        # Display password strength bar
        print("\n" + "-" * 55)
        print(f" Password Strength Indicator: [{bar}]")
        print("-" * 55)

        if strength_points < 3:
            return False, "Weak password ❌: must include uppercase, lowercase, digit, and special character."
        elif strength_points == 3:
            return True, "Moderate password ⚠️: consider adding the missing character type for extra strength."
        return True, "Strong password ✅: good job!"
        
# ------------------- Session Manager -------------------
class SessionManager:
    """Handles creation and storage of session tokens."""

    DATA_DIR = Path("Data")
    SESSION_FILE = DATA_DIR / "sessions.txt"
    DATA_DIR.mkdir(exist_ok=True)

    @staticmethod
    def create_session(username: str) -> str:
        token = secrets.token_hex(16)
        with open(SessionManager.SESSION_FILE, "a") as f:
            f.write(f"{username},{token}\n")
        print(f"🛡️ Session token created: {token}")
        return token
    
class AuthManager:
    """Handles user registration and login."""

    def __init__(self, db: DatabaseManager, hasher: Password_Hasher):
        self._db = db
        self._hasher = hasher

    # --------- Step 8. Implement the User Existence Check
    def user_exists(self, username: str) -> bool:
        """
        Checks if a username already exists in the user database. 

        Args:
            username (str): The username to check

        Returns:
            bool: True if the user exists, False otherwise
        """
        try:
            # Case-insensitive check in the database
            row = self._db.fetch_one(
                "SELECT id FROM users WHERE LOWER(username) = LOWER(?)",
                (username,)
            )
            return row is not None

        # Error handling to prevent crashes          
        except Exception as e:
            print(f"❌ Error checking user existence: {e}")
            return False


    def register_user(self, username: str, password: str, role: str = "user") -> tuple[bool, str]:
        """
        Register a new user with hashed password and role.

        Args:
            username (str): Username for login.
            password (str): Plaintext password.
            role (str): User role ('user', 'admin', 'analyst').

        Returns:
            tuple: (success: bool, message: str)
        """

        # -------------------------------
        # Validate if username exists
        # -------------------------------
        if self.user_exists(username):
            return False, f"❌ Username '{username}' already exists."

        # -------------------------------
        # Hash password using OOP hasher
        # -------------------------------
        password_hash = self._hasher.hash_password(password)
        if not password_hash:
            return False, "❌ Failed to hash password."

        # -------------------------------
        # Insert new user
        # -------------------------------
        try:
            self._db.execute_query(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role)
            )
            return True, f"✅ User '{username}' registered successfully."
            
        except Exception as e:
            return False, f"❌ Registration failed: {e}"
            
        
    def login_user(self, username: str, password: str) -> tuple[Optional[User], str]:
            """
            Authenticate a user against the database.

            Args:
                username (str): User's login name
                password (str): Plaintext password

            Returns:
                tuple: (success: bool, message: str)
            """
            try:
                # Fetch user by username (case-insensitive)
                row = self._db.fetch_one(
                    "SELECT username, password_hash, role FROM users WHERE LOWER(username) = LOWER(?)",
                    (username,)
                )

                if not row:
                    return None, "❌ Username not found."

                username_db, password_hash_db, role_db = row

                # Verify password using Password_Hasher
                if self._hasher.verify_password(password, password_hash_db):
                    return User(username_db, password_hash_db, role_db), f"✅ Welcome, {username_db}!"
                else:
                    return None, "❌ Incorrect password."

            except Exception as e:
                return None, f"❌ Login failed: {e}"


# ============================================================================================
# """
# Name: Emaan Fatima
# MISI: M01041173
# Course: CST1510 - Programming for Data Communication and Networks
# CST1510 Week 7 Lab: Secure Authentication System (OOP Version)
# """

# import bcrypt
# import os
# from pathlib import Path
# import string
# import re
# import time
# import secrets


# class AuthSystem:
#     MAX_ATTEMPTS = 3
#     ACCOUNT_LOCK_TIME = 300  # 5 minutes

#     BASE_DIR = Path(__file__).resolve().parent
#     DATA_DIR = Path(r"C:\CST1510\CW2_CST1510_M01041173\DATA")
#     DATA_DIR.mkdir(parents=True, exist_ok=True)

#     USER_DATA_FILE = DATA_DIR / "users.txt"
#     SESSION_FILE = DATA_DIR / "sessions.txt"

#     WEAK_PASSWORDS = [
#         "password", "admin", "welcome", "login", "letmein",
#         "iloveyou", "monkey", "dragon", "sunshine", "princess",
#         "freedom", "whatever", "trustno1", "hello", "pass",
#         "qwerty", "abc123", "123456", "12345678", "12345"
#     ]

#     def __init__(self):
#         self.failed_attempts = {}

#     # ---------------- Password Handling ----------------
#     @staticmethod
#     def hash_password(password: str) -> str:
#         password_bytes = password.encode('utf-8')
#         salt = bcrypt.gensalt()
#         hashed = bcrypt.hashpw(password_bytes, salt)
#         return hashed.decode('utf-8')

#     @staticmethod
#     def verify_password(password: str, hashed: str) -> bool:
#         try:
#             return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
#         except Exception as e:
#             print(f"Password verification error: {e}")
#             return False

#     # ---------------- User Management ----------------
#     def user_exists(self, username: str) -> bool:
#         if not os.path.exists(self.USER_DATA_FILE):
#             return False
#         try:
#             with open(self.USER_DATA_FILE, "r") as f:
#                 for line in f:
#                     if username.lower() == line.strip().split(",")[0].lower():
#                         return True
#         except Exception as e:
#             print(f"Error checking user existence: {e}")
#         return False

#     def register_user(self, username: str, password: str, role: str = "user") -> bool:
#         if self.user_exists(username):
#             print(f"Error: Username '{username}' already exists.")
#             return False

#         hashed_password = self.hash_password(password)
#         role = role.lower() if role.lower() in ["user", "admin", "analyst"] else "user"

#         try:
#             with open(self.USER_DATA_FILE, "a") as f:
#                 f.write(f"{username},{hashed_password},{role}\n")
#             print(f"User '{username}' - {role} registered successfully!")
#             return True
#         except Exception as e:
#             print(f"Error registering user: {e}")
#             return False

#     # ---------------- Login ----------------
#     def login_user(self, username: str, password: str):
#         if not os.path.exists(self.USER_DATA_FILE):
#             return "⚠️ No users registered yet."

#         if username not in self.failed_attempts:
#             self.failed_attempts[username] = 0

#         if self.failed_attempts[username] >= self.MAX_ATTEMPTS:
#             return f"🚫 Account is locked. Wait {self.ACCOUNT_LOCK_TIME // 60} minutes."

#         try:
#             with open(self.USER_DATA_FILE, "r") as f:
#                 for line in f:
#                     user, hashed, role = line.strip().split(",", 2)
#                     if user == username:
#                         if self.verify_password(password, hashed):
#                             self.failed_attempts[username] = 0
#                             return True
#                         self.failed_attempts[username] += 1
#                         remaining = self.MAX_ATTEMPTS - self.failed_attempts[username]
#                         if remaining > 0:
#                             return f"❌ Incorrect password. Attempts remaining: {remaining}"
#                         else:
#                             self.lock_account(username)
#         except Exception as e:
#             print(f"Login error: {e}")
#             return False
#         return "❌ Username not found."

#     def lock_account(self, username):
#         print("🚫 Too many failed attempts. Account locked for 5 minutes.")
#         remaining_time = self.ACCOUNT_LOCK_TIME
#         while remaining_time > 0:
#             minutes, seconds = divmod(remaining_time, 60)
#             print(f"\r🔒 Try again in {minutes}m {seconds}s", end="")
#             time.sleep(1)
#             remaining_time -= 1
#         print("\n🔓 Account unlocked.")
#         self.failed_attempts[username] = 0

#     # ---------------- Validation ----------------
#     @staticmethod
#     def validate_username(username: str) -> tuple:
#         if not username: return False, "Username cannot be empty."
#         if len(username) < 4 or len(username) > 20: return False, "Username length must be 4-20."
#         if not re.match("^[A-Za-z0-9_]+$", username): return False, "Invalid characters."
#         if username.startswith("_") or username.endswith("_"): return False, "Cannot start/end with underscore."
#         if username.isdigit(): return False, "Cannot be entirely numeric."
#         if " " in username: return False, "Cannot contain spaces."
#         return True, "Valid username."

#     @staticmethod
#     def validate_password(password: str, username: str) -> tuple:
#         if not password: return False, "Password cannot be empty."
#         if len(password) < 6 or len(password) > 50: return False, "Password length must be 6-50."
#         if not (re.search(r"[a-z]", password) and re.search(r"[A-Z]", password) and re.search(r"\d", password)):
#             return False, "Must include uppercase, lowercase, digit."
#         if " " in password: return False, "Cannot contain spaces."
#         if username.lower() in password.lower(): return False, "Cannot contain username."
#         return True, "Valid password."

#     def check_password_strength(self, password: str) -> tuple:
#         upper = lower = digit = special = False
#         for char in password:
#             if char.isupper(): upper = True
#             elif char.islower(): lower = True
#             elif char.isdigit(): digit = True
#             elif char in string.punctuation: special = True
#         points = upper + lower + digit + special
#         if points < 3: return False, "Weak password ❌"
#         elif points == 3: return True, "Moderate password ⚠️"
#         return True, "Strong password ✅"

#     # ---------------- Session Management ----------------
#     def create_session(self, username):
#         token = secrets.token_hex(16)
#         with open(self.SESSION_FILE, "a") as f:
#             f.write(f"{username},{token}\n")
#         print(f"🛡️ Session token created: {token}")
#         return token

#     # ---------------- Menu ----------------
#     def display_menu(self):
#         print("\n" + "="*60)
#         print("🧠 MULTI-DOMAIN INTELLIGENCE PLATFORM 🧠".center(60))
#         print("🔒 Secure Authentication System 🔒".center(60))
#         print("="*60 + "\n")
#         for option in ["[1] ✨ Register a new user", "[2] 🔑 Login", "[3] ❌ Exit"]:
#             print(option)
#         print("-"*60)

#     # ---------------- Main Loop ----------------
#     def run(self):
#         while True:
#             self.display_menu()
#             choice = input("Select option (1-3): ").strip()
#             if choice == '1':
#                 self.handle_registration()
#             elif choice == '2':
#                 self.handle_login()
#             elif choice == '3':
#                 print("Exiting... Goodbye!")
#                 break
#             else:
#                 print("Invalid choice. Try again.")

#     # ---------------- Registration/Login Handlers ----------------
#     def handle_registration(self):
#         print("\n--- USER REGISTRATION ---")
#         for _ in range(3):
#             username = input("Enter username: ").strip()
#             valid, msg = self.validate_username(username)
#             if not valid:
#                 print(msg)
#                 continue
#             if self.user_exists(username):
#                 print("Username exists. Try another.")
#                 continue

#             for _ in range(3):
#                 password = input("Enter password: ").strip()
#                 valid, msg = self.validate_password(password, username)
#                 if not valid:
#                     print(msg)
#                     continue
#                 strong, strength_msg = self.check_password_strength(password)
#                 print(strength_msg)
#                 confirm = input("Confirm password: ").strip()
#                 if password != confirm:
#                     print("Passwords do not match.")
#                     continue
#                 self.register_user(username, password)
#                 return
#         print("Registration failed. Returning to menu.")

#     def handle_login(self):
#         print("\n--- USER LOGIN ---")
#         username = input("Enter username: ").strip()
#         while True:
#             password = input("Enter password: ").strip()
#             status = self.login_user(username, password)
#             if status is True:
#                 print("✅ Login successful!")
#                 self.create_session(username)
#                 input("Press Enter to return to menu...")
#                 break
#             else:
#                 print(status)
#                 if "locked" in str(status) or "not found" in str(status):
#                     break


# if __name__ == "__main__":
#     auth = AuthSystem()
#     auth.run()
