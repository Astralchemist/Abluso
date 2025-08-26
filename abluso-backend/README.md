# AbluSO - Advanced Security Operations Center Backend

## Overview

AbluSO (Advanced Blue Security Operations) is a comprehensive Security Operations Center (SOC) tool designed for real-time threat detection, analysis, and response. This backend provides a robust API for managing security operations with advanced detection engines and real-time monitoring capabilities.

## 🚀 Features

### Core Capabilities
- **Real-time Threat Detection**: Advanced detection engines for exploit chains, ROP chains, and payload analysis
- **System Monitoring**: Comprehensive monitoring of kernel, GPU, and system processes
- **Persistence Hunting**: Advanced detection of persistence mechanisms and stealth techniques
- **Real-time Notifications**: WebSocket-based real-time alerts and notifications
- **Role-based Access Control**: Secure authentication with granular permissions
- **Analytics Dashboard**: Comprehensive metrics and reporting capabilities

### Security Features
- **Rate Limiting**: Configurable rate limits per endpoint and user
- **Input Sanitization**: Advanced protection against injection attacks
- **Comprehensive Logging**: Security event logging and audit trails
- **Error Handling**: Standardized error responses with security considerations
- **JWT Authentication**: Secure token-based authentication with Supabase

### API Features
- **OpenAPI Documentation**: Comprehensive API documentation with Swagger UI
- **Request Validation**: Strict input validation and sanitization
- **Response Schemas**: Standardized response formats
- **Versioning Support**: API versioning for backward compatibility
- **Testing Framework**: Comprehensive test suite with high coverage

## 📁 Project Structure

```
abluso-backend/
├── app/
│   ├── api/                    # API endpoints
│   │   ├── auth/              # Authentication endpoints
│   │   ├── threat_detection/  # Threat detection APIs
│   │   ├── monitoring/        # System monitoring APIs
│   │   ├── notifications/     # Notification management
│   │   └── dashboard/         # Dashboard analytics
│   ├── core/                  # Core functionality
│   │   ├── config.py         # Configuration management
│   │   ├── security.py       # Security utilities
│   │   ├── middleware.py     # Custom middleware
│   │   ├── exceptions.py     # Exception handling
│   │   ├── validation.py     # Input validation
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── logging_config.py # Logging configuration
│   │   ├── documentation.py  # OpenAPI documentation
│   │   ├── supabase/         # Supabase integration
│   │   └── websocket/        # WebSocket management
│   ├── models/               # Data models
│   └── main.py              # FastAPI application
├── detection_engines/        # Security detection tools
│   ├── threat_detection/     # Threat detection engines
│   ├── system_monitoring/    # System monitoring tools
│   ├── persistence_hunting/  # Persistence detection
│   └── advanced_analysis/    # Advanced analysis tools
├── tests/                   # Test suite
├── requirements.txt         # Python dependencies
├── supabase_schema.sql     # Database schema
└── .env.example            # Environment variables template
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9+
- PostgreSQL (via Supabase)
- Redis (optional, for rate limiting)
- Git

### 1. Clone Repository
```bash
git clone <repository-url>
cd abluso-backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Supabase
1. Create a new Supabase project at https://supabase.com
2. Run the SQL schema from `supabase_schema.sql` in your Supabase SQL editor
3. Get your project URL and API keys from Supabase settings

### 5. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```env
# Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis (optional)
REDIS_URL=redis://localhost:6379

# Application Settings
DEBUG=True
APP_NAME=AbluSO
API_V1_STR=/api/v1
```

### 6. Run the Application
```bash
python app/main.py
```

The API will be available at: http://localhost:8000

## 📚 API Documentation

Once the application is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SUPABASE_URL` | Supabase project URL | Required |
| `SUPABASE_ANON_KEY` | Supabase anonymous key | Required |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key | Required |
| `SECRET_KEY` | JWT secret key | Required |
| `DEBUG` | Enable debug mode | `True` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiration | `30` |

### Rate Limiting

Default rate limits:
- **Authentication**: 10 requests per minute
- **Scanning Operations**: 20 requests per 5 minutes
- **General API**: 1000 requests per hour

Configure in `app/core/middleware.py`.

## 🧪 Testing

### Run All Tests
```bash
pytest
```

### Run Specific Test Categories
```bash
pytest -m auth          # Authentication tests
pytest -m security      # Security tests
pytest -m api          # API endpoint tests
```

### Run with Coverage
```bash
pytest --cov=app tests/
```

## 🔒 Security Features

### Input Validation
- Comprehensive input sanitization
- Protection against XSS, SQL injection, and path traversal
- Strict data type validation with Pydantic

### Authentication & Authorization
- JWT-based authentication
- Role-based access control (Admin, Analyst, Viewer)
- Secure password handling with bcrypt

### Rate Limiting
- Per-IP and per-user rate limiting
- Configurable limits by endpoint type
- Redis-backed rate limiting for scalability

### Security Headers
- HSTS, X-Frame-Options, X-Content-Type-Options
- CSP (Content Security Policy)
- CORS configuration

### Logging & Monitoring
- Comprehensive security event logging
- Structured logging with JSON format
- Separate logs for security, API, and performance events

## 🔧 Detection Engines

### Threat Detection (5 engines)
- **Exploit Chain Detector**: Detects chained exploitation attempts
- **ROP Chain Detector**: Identifies return-oriented programming attacks
- **Staged Payload Detector**: Analyzes multi-stage payloads
- **Comprehensive Evasion Detector**: Detects evasion techniques
- **GPU Traffic Masquerading Detector**: Monitors GPU-based attacks

### System Monitoring (5 engines)
- **Kernel Monitoring System**: Monitors kernel-level activities
- **GPU Process Monitor**: Tracks GPU processes and security
- **Sandbox Escape Monitor**: Detects sandbox escape attempts
- **IPC Validation Framework**: Validates inter-process communication

### Persistence Hunting (5 engines)
- **Persistence Hunting Toolkit**: Comprehensive persistence detection
- **Redundant Persistence Hunter**: Detects multiple persistence methods
- **Subtle Persistence Detector**: Finds stealth persistence mechanisms
- **Systemd Override Detector**: Monitors systemd service modifications
- **WMI Persistence Detector**: Detects Windows WMI persistence

### Advanced Analysis (7 engines)
- **Use-After-Free Analysis**: Analyzes UAF vulnerabilities
- **IOCTL Fuzzer**: Tests IOCTL interface security
- **Living off the Land Detection**: Detects LoTL techniques
- **Mobile Accessibility Detector**: Mobile-specific security analysis
- **JIT Detection Rules**: Just-in-time compilation security
- **Kernel UAF Analysis**: Kernel-level UAF detection
- **Shader Exploit Detection**: GPU shader security analysis

## 📊 API Endpoints

### Authentication
- `POST /api/v1/auth/signup` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user info

### Threat Detection
- `GET /api/v1/threats` - List threats
- `GET /api/v1/threats/{id}` - Get specific threat
- `POST /api/v1/threats` - Create threat
- `PUT /api/v1/threats/{id}` - Update threat
- `POST /api/v1/scan/exploit-chain` - Run exploit chain scan
- `POST /api/v1/scan/rop-chain` - Run ROP chain scan
- `POST /api/v1/scan/payload-analysis` - Run payload analysis
- `POST /api/v1/scan/comprehensive` - Run comprehensive scan
- `GET /api/v1/metrics` - Get threat metrics

### System Monitoring
- `GET /api/v1/monitoring/status` - Get all system status
- `GET /api/v1/monitoring/status/{type}` - Get specific monitoring status
- `GET /api/v1/monitoring/metrics` - Get system metrics
- `GET /api/v1/monitoring/alerts` - Get monitoring alerts
- `GET /api/v1/monitoring/health` - Get system health summary

### Notifications
- `GET /api/v1/notifications` - Get user notifications
- `GET /api/v1/notifications/unread-count` - Get unread count
- `POST /api/v1/notifications` - Create notification
- `PUT /api/v1/notifications/{id}` - Update notification
- `DELETE /api/v1/notifications/{id}` - Delete notification
- `POST /api/v1/notifications/broadcast` - Broadcast notification (admin)

### Dashboard
- `GET /api/v1/dashboard/overview` - Dashboard overview
- `GET /api/v1/dashboard/threat-distribution` - Threat distribution
- `GET /api/v1/dashboard/threat-timeline` - Threat timeline
- `GET /api/v1/dashboard/system-health` - System health summary

## 🔧 Development

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Write comprehensive docstrings
- Maintain test coverage above 90%

### Pre-commit Setup
```bash
pip install pre-commit
pre-commit install
```

### Database Migrations
When updating the database schema:
1. Update `supabase_schema.sql`
2. Run the updated SQL in Supabase
3. Update corresponding Pydantic models

## 🚀 Deployment

### Production Configuration
1. Set `DEBUG=False` in production
2. Use strong `SECRET_KEY`
3. Configure proper CORS origins
4. Set up Redis for rate limiting
5. Configure proper logging levels

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the test files for usage examples

## 🔗 Related Projects

- **AbluSO Frontend**: React-based dashboard interface
- **AbluSO CLI**: Command-line interface for SOC operations
- **AbluSO Agents**: Distributed detection agents