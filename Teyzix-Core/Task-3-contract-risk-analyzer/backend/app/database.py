import logging
import uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
from sqlalchemy.types import TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as pgUUID

from app.config import settings

logger = logging.getLogger("app.database")

# Platform-independent GUID type for UUID support in Postgres and SQLite
class GUID(TypeDecorator):
    """Platform-independent GUID type.
    Uses PostgreSQL's UUID type, otherwise CHAR(36), storing as string.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(pgUUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            if isinstance(value, uuid.UUID):
                return str(value)
            return value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            return uuid.UUID(value)


# Attempt PostgreSQL connection, fallback to SQLite on OperationalError
engine_args = {"pool_pre_ping": True}
db_url = settings.DATABASE_URL

if db_url.startswith("sqlite"):
    engine_args = {"connect_args": {"check_same_thread": False}}
    engine = create_engine(db_url, **engine_args)
    logger.info("Connected to SQLite database successfully.")
else:
    try:
        engine = create_engine(db_url, **engine_args)
        # Test connection
        with engine.connect() as conn:
            pass
        logger.info("Connected to PostgreSQL database successfully.")
    except (OperationalError, Exception) as e:
        logger.warning(f"PostgreSQL connection failed ({e}). Falling back to SQLite.")
        sqlite_url = "sqlite:///./contract_analyzer.db"
        engine_args = {"connect_args": {"check_same_thread": False}}
        engine = create_engine(sqlite_url, **engine_args)
        # Update DATABASE_URL so settings reflects the fallback if needed
        settings.DATABASE_URL = sqlite_url

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

