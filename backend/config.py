import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # MongoDB Configuration
    MONGO_URI = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
    DB_NAME = "nyaaydheesai"
    
    # JWT Configuration
    JWT_SECRET_KEY = "nyaaydheesai-super-secret-key-2024"
    JWT_EXPIRATION_HOURS = 24
    
    # Super Owner Accounts (Pre-seeded) - Highest privilege
    SUPER_OWNERS = [
        {
            "email": "vp312600@gmail.com",
            "password": "Vishal@26",
            "name": "Vishal Patel",
            "role": "super_owner"
        },
        {
            "email": "alokvinodsingh02@gmail.com",
            "password": "Alok@21",
            "name": "Alok Singh",
            "role": "super_owner"
        }
    ]
    
    # Email Configuration
    EMAIL_CONFIG = {
        "SMTP_HOST": os.getenv("SMTP_HOST", "smtp.gmail.com"),
        "SMTP_PORT": int(os.getenv("SMTP_PORT", "587")),
        "SMTP_USER": os.getenv("SMTP_USER", ""),  # Set in .env file
        "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD", ""),  # App password for Gmail
        "FROM_EMAIL": os.getenv("FROM_EMAIL", "noreply@caseharmony.com"),
        "FROM_NAME": "Case Harmony - NyaayDheesAI"
    }
