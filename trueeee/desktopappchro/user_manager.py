import os
import hashlib

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

USER_FILE = 'users.txt'

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def load_users():
    users = {}
    if os.path.exists(USER_FILE):
        with open(USER_FILE, 'r') as f:
            for line in f:
                if ':' in line:
                    username, hashed = line.strip().split(':', 1)
                    users[username] = hashed
    return users

def save_users(users):
    with open(USER_FILE, 'w') as f:
        for username, hashed in users.items():
            f.write(f'{username}:{hashed}\n')

def check_user(username, password):
    users = load_users()
    hashed = hash_password(password)
    return users.get(username) == hashed

def add_user(username, password):
    users = load_users()
    if username in users:
        return False
    users[username] = hash_password(password)
    save_users(users)
    return True

def change_password(username, old_password, new_password):
    users = load_users()
    if users.get(username) != hash_password(old_password):
        return False
    users[username] = hash_password(new_password)
    save_users(users)
    return True 