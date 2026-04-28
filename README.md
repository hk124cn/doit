# DOIT - Programming Practice System

A full-stack web application for Python programming practice with code execution, AI-powered feedback, and challenge modes.

## Features

- **User Authentication**: Register, login with JWT tokens
- **Problem Bank**: 22 Python problems (beginner to advanced)
- **Code Execution**: Docker sandbox with resource limits
- **AI Code Review**: Rule-based analysis + multiple AI provider support
- **Challenge Mode**: Timed challenges with scoring
- **Progress Tracking**: Submission history and analytics

## Tech Stack

**Backend**
- FastAPI 0.109.0
- SQLAlchemy 2.0 + SQLite
- Docker for code execution
- JWT authentication
- Pydantic v2

**Frontend**
- Vue 3 + Element Plus
- Vite build tool
- Axios for API calls
- Vue Router

## Quick Start

### Prerequisites
- Python 3.13+
- Node.js 20+
- Docker (running)
- 4GB+ free RAM (recommended)

### Setup & Run

```bash
# 1. Backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

### Initial Data
The database (`backend/app.db`) is pre-loaded with 22 Python problems. To re-import:

```bash
cd backend
source ../venv/bin/activate
python load_problems_direct.py
```

## Configuration

### Backend Environment (.env)
Create `backend/.env`:
```env
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENCRYPTION_KEY=generate-with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
OPENAI_API_KEY=your-key-here  # optional
```

### AI Providers
Configure in the app UI after registration:
- OpenAI (GPT-4/3.5)
- Anthropic Claude
- DeepSeek
- Ollama (local)

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/          # Routers
│   │   ├── core/         # Config, DB, JWT, security
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   └── main.py       # FastAPI app entry
│   ├── requirements.txt
│   └── app.db            # SQLite database
├── frontend/
│   ├── src/
│   │   ├── views/        # Vue pages
│   │   ├── services/     # API client
│   │   └── router/       # Routes
│   └── vite.config.js
├── problems/              # Problem JSON files
├── nsjail-configs/        # (Unused, switched to Docker)
└── load_problems_direct.py
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | User registration |
| POST | /auth/login | User login |
| GET | /problems/ | List problems (filterable) |
| GET | /problems/{id} | Get problem detail |
| POST | /submit | Submit code for evaluation |
| GET | /submissions/history | User submission history |
| POST | /ai-config | Manage AI configuration |
| POST | /challenge/start | Start a challenge |
| GET | /health | Health check |

## Problem Categories

- **basics**: 5 problems (arithmetic, conditions, loops)
- **data_structures**: 5 problems (lists, dicts, strings)
- **oop**: 3 problems (classes, encapsulation)
- **algorithms**: 6 problems (binary search, DP, sorting, LCS)
- **stdlib**: 3 problems (file IO, JSON, datetime)

## Development Notes

### Docker Execution
- Container: `python:3.13-alpine`
- Memory limit: 128MB
- Network: disabled
- Filesystem: read-only
- Timeout: 10 seconds

### Memory Optimization
If running low on RAM (<500MB free), consider:
- Stopping other services
- Disabling debug mode: remove `--reload`
- Reducing log level: `--log-level warning`

### Tested Compatibility
- Python 3.13
- FastAPI 0.109.0
- SQLAlchemy 2.0.49
- Docker 20.10+
- Node.js 20+ (npm 10+)

## License

MIT

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

**Note**: This project was developed with limited resources. For production deployment, consider:
- PostgreSQL instead of SQLite
- Redis for caching
- Nginx reverse proxy
- HTTPS with TLS
- Rate limiting
- Comprehensive test suite
- CI/CD pipeline