"""
Authentication module for EcoPulse
Handles user login, role management, and session control
"""

import streamlit as st
import json
import hashlib
from pathlib import Path

def load_user_credentials():
    """Load user credentials from JSON file"""
    try:
        with open('user_credentials.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Return default credentials if file doesn't exist
        return {
            "factory1": {"password": "password123", "role": "factory"},
            "factory2": {"password": "password123", "role": "factory"},
            "factory3": {"password": "password123", "role": "factory"},
            "factory4": {"password": "password123", "role": "factory"},
            "admin": {"password": "admin123", "role": "government"},
            "supervisor": {"password": "super123", "role": "government"}
        }

def hash_password(password):
    """Simple password hashing (in production, use proper hashing)"""
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(username, password):
    """Authenticate user credentials"""
    credentials = load_user_credentials()
    
    if username in credentials:
        # For demo purposes, using plain text comparison
        # In production, implement proper password hashing
        if credentials[username]["password"] == password:
            return True
    
    return False

def get_user_role(username):
    """Get user role (factory or government)"""
    credentials = load_user_credentials()
    
    if username in credentials:
        return credentials[username]["role"]
    
    return None

def logout_user():
    """Logout current user and clear session"""
    st.session_state.authenticated = False
    st.session_state.user_role = None
    st.session_state.factory_id = None
    
    # Clear other session state variables
    keys_to_clear = [
        'nav_selection', 'forecast_generated', 'reduction_percent', 
        'forecast_hours', 'mqtt_started'
    ]
    
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]

def is_authenticated():
    """Check if user is currently authenticated"""
    return st.session_state.get('authenticated', False)

def get_current_user_role():
    """Get current user's role"""
    return st.session_state.get('user_role', None)

def get_current_factory_id():
    """Get current factory ID (for factory users)"""
    return st.session_state.get('factory_id', None)

def require_authentication(func):
    """Decorator to require authentication for functions"""
    def wrapper(*args, **kwargs):
        if not is_authenticated():
            st.error("Authentication required")
            return None
        return func(*args, **kwargs)
    return wrapper

def require_role(required_role):
    """Decorator to require specific role for functions"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not is_authenticated():
                st.error("Authentication required")
                return None
            
            if get_current_user_role() != required_role:
                st.error(f"Access denied. Required role: {required_role}")
                return None
            
            return func(*args, **kwargs)
        return wrapper
    return decorator
