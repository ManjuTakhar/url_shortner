import string
import random
from app.database import SessionLocal
from app.models import URL


def generate_short_code(length: int = 6) -> str:
    """Generate a random short code"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def get_unique_short_code(length: int = 6) -> str:
    """Generate a unique short code that doesn't exist in the database"""
    # TODO: Add race condition handling - use database unique constraint with retry logic
    # TODO: Add maximum retry limit to prevent infinite loops
    # TODO: Consider using Redis SET for faster uniqueness checks
    # TODO: Add logging for collision detection
    db = SessionLocal()
    try:
        max_retries = 100  # TODO: Make this configurable
        retries = 0
        while retries < max_retries:
            code = generate_short_code(length)
            existing = db.query(URL).filter(URL.short_code == code).first()
            if not existing:
                return code
            retries += 1
        raise Exception(f"Failed to generate unique code after {max_retries} attempts")
    finally:
        db.close()

