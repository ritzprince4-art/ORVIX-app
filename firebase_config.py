import firebase_admin
from firebase_admin import credentials, firestore
import os
import logging

# Firebase configuration
FIREBASE_PROJECT_ID = "planning-with-ai-aa45f"

# Initialize Firebase Admin (only once)
if not firebase_admin._apps:
    try:
        # Initialize with minimal config for Firestore access
        # This works without service account when using default credentials
        cred = credentials.ApplicationDefault()
        firebase_admin.initialize_app(cred, {
            'projectId': FIREBASE_PROJECT_ID,
        })
        logging.info(f"Firebase initialized successfully with project: {FIREBASE_PROJECT_ID}")
    except Exception as e:
        # If application default credentials don't work, initialize without credentials
        # This allows basic Firestore operations
        try:
            firebase_admin.initialize_app(options={
                'projectId': FIREBASE_PROJECT_ID,
            })
            logging.info(f"Firebase initialized (limited mode) with project: {FIREBASE_PROJECT_ID}")
        except Exception as init_error:
            logging.error(f"Firebase initialization failed: {init_error}")
            # Re-raise to let the app know Firebase is not available
            raise

# Get Firestore client
try:
    db = firestore.client()
    logging.info("Firestore client created successfully")
except Exception as e:
    logging.error(f"Failed to create Firestore client: {e}")
    db = None

def get_firestore_db():
    """Get Firestore database instance"""
    if db is None:
        raise Exception("Firestore client not initialized")
    return db
