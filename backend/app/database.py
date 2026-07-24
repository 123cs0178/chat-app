from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import DATABASE_URL

# The engine is the actual connection to PostgreSQL
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal is a factory — each request gets its own session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class all our models will inherit from
Base = declarative_base()


def get_db():
    """
    Dependency function — FastAPI calls this to provide a DB session
    to any route that needs it. Automatically closes the session when
    the request is done, even if an error occurred.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
