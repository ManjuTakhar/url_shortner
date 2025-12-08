# URL Shortener Service

A fast and scalable URL shortener service built with FastAPI, PostgreSQL, and Redis.

## Features

- **Shorten URLs**: Convert long URLs into short, manageable codes
- **Redirect**: Automatically redirect short codes to original URLs
- **PostgreSQL**: Persistent storage for URL mappings
- **Redis Caching**: Fast lookups with Redis caching layer
- **Click Tracking**: Track the number of times each short URL is accessed

## Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **PostgreSQL**: Relational database for persistent storage
- **Redis**: In-memory cache for fast lookups
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation using Python type annotations

## Project Structure

```
url_shortner/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application and routes
│   ├── config.py         # Configuration settings
│   ├── database.py       # Database connection and session
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas for request/response
│   ├── redis_client.py   # Redis connection
│   └── utils.py          # Utility functions
├── docker-compose.yml    # Docker setup for PostgreSQL and Redis
├── requirements.txt      # Python dependencies
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Docker and Docker Compose (for running PostgreSQL and Redis)
- pip (Python package manager)

### Installation

1. **Clone the repository** (if applicable) or navigate to the project directory

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` file with your configuration if needed (defaults should work for local development)

5. **Start PostgreSQL and Redis using Docker Compose**:
   ```bash
   docker-compose up -d
   ```

6. **Run the application**:
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. Shorten URL
**POST** `/shorten`

Create a short URL from a long URL.

**Request Body:**
```json
{
  "url": "https://www.example.com/very/long/url/path"
}
```

**Response:**
```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://www.example.com/very/long/url/path",
  "created_at": "2024-01-01T12:00:00"
}
```

### 2. Redirect
**GET** `/{short_code}`

Redirect to the original URL. This endpoint automatically redirects users to the original URL.

**Example:**
```
GET http://localhost:8000/abc123
→ Redirects to: https://www.example.com/very/long/url/path
```

### 3. Get URL Info
**GET** `/info/{short_code}`

Get information about a short URL including click count.

**Response:**
```json
{
  "short_code": "abc123",
  "original_url": "https://www.example.com/very/long/url/path",
  "clicks": 42,
  "created_at": "2024-01-01T12:00:00"
}
```

### 4. Health Check
**GET** `/`

Check if the service is running.

**Response:**
```json
{
  "message": "URL Shortener Service",
  "status": "running"
}
```

## API Documentation

Once the server is running, you can access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Usage Examples

### Using curl

**Shorten a URL:**
```bash
curl -X POST "http://localhost:8000/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com"}'
```

**Get URL info:**
```bash
curl "http://localhost:8000/info/abc123"
```

### Using Python requests

```python
import requests

# Shorten a URL
response = requests.post(
    "http://localhost:8000/shorten",
    json={"url": "https://www.example.com"}
)
data = response.json()
print(f"Short URL: {data['short_url']}")

# Get URL info
info = requests.get(f"http://localhost:8000/info/{data['short_code']}")
print(info.json())
```

## Configuration

Configuration is managed through environment variables (see `.env.example`):

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_HOST`: Redis host address
- `REDIS_PORT`: Redis port
- `REDIS_DB`: Redis database number
- `REDIS_PASSWORD`: Redis password (optional)
- `BASE_URL`: Base URL for generating short URLs
- `SHORT_CODE_LENGTH`: Length of generated short codes (default: 6)

## Database Schema

The `urls` table contains:
- `id`: Primary key
- `short_code`: Unique short code (indexed)
- `original_url`: Original long URL
- `created_at`: Timestamp of creation
- `clicks`: Number of times the URL was accessed

## Redis Caching

Redis is used to cache:
- Short code → Original URL mappings (1 hour TTL)
- Original URL → Short code mappings (1 hour TTL)

This significantly improves lookup performance for frequently accessed URLs.

## Development

To run in development mode with auto-reload:
```bash
uvicorn app.main:app --reload
```

## Known Issues & TODO

This section lists known issues, improvements, and features that need to be implemented for production readiness.

### Critical Issues

1. **Database Migrations**
   - Currently using `Base.metadata.create_all()` which is not suitable for production
   - **Fix**: Implement Alembic for proper database migrations
   - **Location**: `app/main.py` line 12

2. **Race Condition in Code Generation**
   - `get_unique_short_code()` can have collisions under high concurrency
   - **Fix**: Add database unique constraint with retry logic or use Redis SET for faster checks
   - **Location**: `app/utils.py` line 13-23

3. **No Error Handling for External Services**
   - No graceful degradation if Redis or PostgreSQL is unavailable
   - **Fix**: Add try-catch blocks and fallback mechanisms
   - **Location**: `app/main.py`, `app/redis_client.py`

### Performance Issues

4. **Click Count Updates Block Requests**
   - Click count updates happen synchronously, slowing down redirects
   - **Fix**: Move to background tasks or use async updates
   - **Location**: `app/main.py` redirect endpoint

5. **No Connection Pooling Configuration**
   - Database and Redis connections lack pool configuration
   - **Fix**: Add pool_size, max_overflow, and timeout settings
   - **Location**: `app/database.py`, `app/redis_client.py`

6. **Inefficient Duplicate URL Handling**
   - Same URL can be shortened multiple times, wasting storage
   - **Fix**: Check for existing URLs before creating new ones
   - **Location**: `app/main.py` shorten endpoint

### Security Issues

7. **No Rate Limiting**
   - API can be abused for spam or DoS attacks
   - **Fix**: Add rate limiting middleware (e.g., slowapi)
   - **Location**: `app/main.py`

8. **No CORS Configuration**
   - Missing CORS settings for web frontend integration
   - **Fix**: Add CORS middleware with appropriate origins
   - **Location**: `app/main.py`

9. **No Input Validation**
   - Limited URL validation and sanitization
   - **Fix**: Add URL normalization, length limits, malicious URL detection
   - **Location**: `app/main.py` shorten endpoint

10. **No URL Expiration**
    - URLs never expire, leading to database bloat
    - **Fix**: Add expiration date field and cleanup job
    - **Location**: `app/models.py`, `app/main.py`

### Missing Features

11. **No Logging**
    - No structured logging for debugging and monitoring
    - **Fix**: Add logging configuration (e.g., Python logging or structlog)
    - **Location**: All files

12. **No Health Check Endpoints**
    - Basic health check doesn't verify database/Redis connectivity
    - **Fix**: Add `/health` endpoint with dependency checks
    - **Location**: `app/main.py`

13. **No Analytics**
    - Missing detailed analytics (referrer, user agent, IP, timestamps)
    - **Fix**: Create analytics table and tracking middleware
    - **Location**: New feature

14. **No Testing**
    - No unit tests, integration tests, or test coverage
    - **Fix**: Add pytest with test suite for all endpoints
    - **Location**: Create `tests/` directory

15. **No API Documentation Updates**
    - Missing error response documentation
    - **Fix**: Add comprehensive OpenAPI schema with error examples
    - **Location**: `app/main.py`, `app/schemas.py`

### Configuration Issues

16. **Hardcoded Cache TTL**
    - Cache expiration time is hardcoded (3600 seconds)
    - **Fix**: Make TTL configurable via environment variables
    - **Location**: `app/main.py`, `app/config.py`

17. **No Maximum Retry Limit**
    - Code generation can theoretically loop forever
    - **Fix**: Add configurable max retry limit (partially fixed in utils.py)
    - **Location**: `app/utils.py`

### Production Readiness

18. **No Monitoring/Alerting**
    - Missing metrics, monitoring, and alerting setup
    - **Fix**: Add Prometheus metrics, health checks, and alerting
    - **Location**: New feature

19. **No Deployment Configuration**
    - Missing Dockerfile, Kubernetes configs, or deployment scripts
    - **Fix**: Add containerization and deployment configurations
    - **Location**: New files

20. **No Environment-Specific Configs**
    - Single configuration for all environments
    - **Fix**: Add separate configs for dev/staging/production
    - **Location**: `app/config.py`

### Code Quality

21. **Missing Type Hints**
    - Some functions lack complete type annotations
    - **Fix**: Add comprehensive type hints throughout codebase
    - **Location**: Various files

22. **No Code Formatting/Linting**
    - Missing black, flake8, mypy configuration
    - **Fix**: Add pre-commit hooks and linting configuration
    - **Location**: New files (`.pre-commit-config.yaml`, `pyproject.toml`)

## Contributing

When fixing issues, please:
1. Update the TODO comments in the code
2. Add tests for new features
3. Update this README with resolved issues
4. Follow Python best practices and PEP 8

## License

MIT
