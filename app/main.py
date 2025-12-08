from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db, engine, Base
from app.models import URL
from app.schemas import URLShortenRequest, URLShortenResponse, URLInfoResponse
from app.utils import get_unique_short_code
from app.config import settings
from app.redis_client import redis_client

# TODO: Replace create_all with Alembic migrations for production use
# Create database tables
Base.metadata.create_all(bind=engine)

# TODO: Add CORS middleware configuration for production
# TODO: Add rate limiting middleware to prevent abuse
# TODO: Add request logging middleware
# TODO: Add error handling middleware for global exception handling
app = FastAPI(title="URL Shortener Service", version="1.0.0")


@app.post("/shorten", response_model=URLShortenResponse, status_code=status.HTTP_201_CREATED)
async def shorten_url(request: URLShortenRequest, db: Session = Depends(get_db)):
    """
    Create a short URL from a long URL
    """
    # TODO: Add input validation - check URL length, block malicious URLs
    # TODO: Add URL normalization (remove trailing slashes, etc.)
    # TODO: Add duplicate URL prevention - check if URL already exists before creating
    # TODO: Add error handling for Redis connection failures (graceful degradation)
    # TODO: Add error handling for database transaction failures
    # TODO: Add logging for URL shortening operations
    # TODO: Add URL expiration date support
    original_url = str(request.url)
    
    # Check Redis cache first
    try:
        cached_code = redis_client.get(f"url:{original_url}")
        if cached_code:
            cached_url = db.query(URL).filter(URL.short_code == cached_code).first()
            if cached_url:
                return URLShortenResponse(
                    short_code=cached_url.short_code,
                    short_url=f"{settings.BASE_URL}/{cached_url.short_code}",
                    original_url=cached_url.original_url,
                    created_at=cached_url.created_at
                )
    except Exception:
        # TODO: Log Redis error and continue without cache
        pass
    
    # Generate unique short code
    short_code = get_unique_short_code(settings.SHORT_CODE_LENGTH)
    
    # Create new URL record
    # TODO: Add database transaction error handling with rollback
    db_url = URL(short_code=short_code, original_url=original_url)
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    
    # Cache in Redis: short_code -> original_url and original_url -> short_code
    # TODO: Make cache TTL configurable
    try:
        redis_client.setex(f"code:{short_code}", 3600, original_url)  # Cache for 1 hour
        redis_client.setex(f"url:{original_url}", 3600, short_code)  # Cache for 1 hour
    except Exception:
        # TODO: Log Redis error but don't fail the request
        pass
    
    return URLShortenResponse(
        short_code=db_url.short_code,
        short_url=f"{settings.BASE_URL}/{db_url.short_code}",
        original_url=db_url.original_url,
        created_at=db_url.created_at
    )


@app.get("/{short_code}")
async def redirect_url(short_code: str, db: Session = Depends(get_db)):
    """
    Redirect to the original URL using the short code
    """
    # TODO: Add input validation for short_code format (alphanumeric, length check)
    # TODO: Add rate limiting per IP to prevent abuse
    # TODO: Add analytics tracking (referrer, user agent, IP, timestamp)
    # TODO: Optimize click count updates - use background tasks or batch updates
    # TODO: Add error handling for Redis connection failures
    # TODO: Add logging for redirect operations
    # TODO: Add support for custom expiration dates
    # TODO: Add validation to prevent redirect loops
    
    # Check Redis cache first
    try:
        cached_url = redis_client.get(f"code:{short_code}")
        if cached_url:
            # Update click count in database (async operation)
            # TODO: Move click count update to background task for better performance
            db_url = db.query(URL).filter(URL.short_code == short_code).first()
            if db_url:
                db_url.clicks += 1
                db.commit()
            return RedirectResponse(url=cached_url, status_code=status.HTTP_302_FOUND)
    except Exception:
        # TODO: Log Redis error and continue without cache
        pass
    
    # If not in cache, query database
    db_url = db.query(URL).filter(URL.short_code == short_code).first()
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )
    
    # Update click count
    db_url.clicks += 1
    db.commit()
    
    # Cache in Redis for future requests
    try:
        redis_client.setex(f"code:{short_code}", 3600, db_url.original_url)
    except Exception:
        # TODO: Log Redis error but don't fail the request
        pass
    
    return RedirectResponse(url=db_url.original_url, status_code=status.HTTP_302_FOUND)


@app.get("/info/{short_code}", response_model=URLInfoResponse)
async def get_url_info(short_code: str, db: Session = Depends(get_db)):
    """
    Get information about a short URL
    """
    db_url = db.query(URL).filter(URL.short_code == short_code).first()
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )
    
    return URLInfoResponse(
        short_code=db_url.short_code,
        original_url=db_url.original_url,
        clicks=db_url.clicks,
        created_at=db_url.created_at
    )


@app.get("/")
async def root():
    """
    Health check endpoint
    """
    # TODO: Add proper health check - verify database and Redis connectivity
    # TODO: Return detailed health status (database, redis, etc.)
    return {"message": "URL Shortener Service", "status": "running"}

