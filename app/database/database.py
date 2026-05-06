# database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os




# Load .env (from backend folder)
load_dotenv()

#Get DB URL
DATABASE_URL = os.getenv("DATABASE_URL")

# Optional safety check
if DATABASE_URL is None:
    raise ValueError("DATABASE_URL is not set in .env")

engine = create_engine(DATABASE_URL,
                       pool_pre_ping=True,     # ✅ reconnect automatically
                       pool_recycle=3600,       # ✅ avoid timeout
                       pool_size=5,
                       max_overflow=10
                       )
SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()