# auth.py
import json
import os

USERS_FILE = "users.json"

def load_users():
    """Loads the user database from the JSON file."""
    if not os.path.exists(USERS_FILE):
        # If file doesn't exist, create it with a default user.
        # This is the part that creates the file on the first run.
        default_users = {"student@example.com": {"password": "password", "is_student": True}}
        save_users(default_users)
        return default_users
    
    try:
        with open(USERS_FILE, 'r') as f:
            content = f.read()
            # Handle case where file might be empty
            if not content:
                return {}
            return json.loads(content)
    except (FileNotFoundError, json.JSONDecodeError):
        # Return empty dict if file is somehow corrupt or missing after the check
        return {}

def save_users(users_dict):
    """Saves the user database to the JSON file."""
    with open(USERS_FILE, 'w') as f:
        json.dump(users_dict, f, indent=4)