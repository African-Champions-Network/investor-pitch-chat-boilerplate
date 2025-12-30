# Setup Guide

## Prerequisites

- Docker and Docker Compose installed
- Python 3.11+ (for local development)
- Node.js 18+ (for frontend)
- DeepSeek API key

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Copy environment file
cp .env.example .env

# Edit .env and add your DeepSeek API key
# DEEPSEEK_API_KEY=your-key-here

# Start all services
docker-compose up -d

# Wait for services to be ready (about 30 seconds)
sleep 30

# Initialize database
docker-compose exec backend alembic upgrade head

# Load knowledge base
docker-compose exec backend python -m app.knowledge_base.loader
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Start development server
npm run dev
```

### 3. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Qdrant Dashboard: http://localhost:6333/dashboard

## Running Without Docker

### Prerequisites

You'll need to install and run these services locally:

1. **PostgreSQL 15+** - Database
2. **Redis 7+** - Caching/session storage
3. **Qdrant** - Vector database
4. **Python 3.11+** - Backend
5. **Node.js 18+** - Frontend

### Step 1: Install Services

#### macOS (using Homebrew):
```bash
# Install PostgreSQL
brew install postgresql@15
brew services start postgresql@15

# Install Redis
brew install redis
brew services start redis

# Install Qdrant (using Docker for Qdrant only, or download binary)
# Option 1: Use Docker just for Qdrant
docker run -d -p 6333:6333 -p 6334:6334 qdrant/qdrant:latest

# Option 2: Download Qdrant binary from https://github.com/qdrant/qdrant/releases
```

#### Linux (Ubuntu/Debian):
```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql-15 postgresql-contrib
sudo systemctl start postgresql

# Install Redis
sudo apt install redis-server
sudo systemctl start redis

# Install Qdrant (download from releases or use Docker)
docker run -d -p 6333:6333 -p 6334:6334 qdrant/qdrant:latest
```

#### Windows:
- Install PostgreSQL from https://www.postgresql.org/download/windows/
- Install Redis from https://redis.io/download (or use WSL)
- Use Docker Desktop for Qdrant: `docker run -d -p 6333:6333 -p 6334:6334 qdrant/qdrant:latest`

### Step 2: Setup Database

```bash
# Create database and user
psql postgres

# In PostgreSQL prompt:
CREATE DATABASE investor_chat;
CREATE USER admin WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE investor_chat TO admin;
\q
```

### Step 3: Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
# Application
ENVIRONMENT=development
DEBUG=True

# Database
DATABASE_URL=postgresql://admin:password@localhost:5432/investor_chat
REDIS_URL=redis://localhost:6379

# Vector Database
VECTOR_DB_URL=http://localhost:6333
VECTOR_DB_API_KEY=

# LLM
DEEPSEEK_API_KEY=your-deepseek-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat

# Security (change in production)
SECRET_KEY=dev-secret-key-change-in-production
AUTH_SECRET_KEY=dev-auth-secret-key-change-in-production

# File Storage
LOCAL_STORAGE_PATH=./storage
EOF

# Edit .env and add your DEEPSEEK_API_KEY
# nano .env  # or use your preferred editor

# Run database migrations
alembic upgrade head

# Load knowledge base
python -m app.knowledge_base.loader

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 4: Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
EOF

# Start development server
npm run dev
```

### Step 5: Verify Services

Open separate terminals and verify:

```bash
# Check PostgreSQL
psql -U admin -d investor_chat -c "SELECT version();"

# Check Redis
redis-cli ping
# Should return: PONG

# Check Qdrant
curl http://localhost:6333/health
# Should return: {"status":"ok"}

# Check Backend
curl http://localhost:8000/health
# Should return health status

# Check Frontend
curl http://localhost:3000
# Should return HTML
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Qdrant Dashboard**: http://localhost:6333/dashboard

## Development

### Running Backend Locally (without Docker)

See "Running Without Docker" section above for complete setup.

### Running Tests

```bash
cd backend
pytest
```

## Adding a New Project

1. Create project directory:
```bash
mkdir -p backend/app/knowledge_base/structure/projects/your-project/{pitch,data-room,tech,legal,faqs,redlines}
```

2. Create `project_config.yaml`:
```yaml
name: "Your Project"
description: "Project description"
status: "active"
access_level: "standard"
owner: "SoftVenue"
version: "2025-12-17"
```

3. Add documents to appropriate folders

4. Create project-specific redlines in `redlines/project_redlines.md`

5. Reload knowledge base:
```bash
docker-compose exec backend python -m app.knowledge_base.loader
```

## Troubleshooting

### Services won't start
- Check Docker is running: `docker ps`
- Check ports are available: `lsof -i :8000`, `lsof -i :3000`, `lsof -i :6333`
- Check logs: `docker-compose logs backend`

### Vector store errors
- Ensure Qdrant is running: `docker-compose ps qdrant`
- Check Qdrant health: `curl http://localhost:6333/health`

### DeepSeek API errors
- Verify API key in `.env`
- Check API key is valid
- Check rate limits

### Frontend connection errors
- Verify `NEXT_PUBLIC_API_URL` in `.env.local`
- Check backend is running: `curl http://localhost:8000/health`
- Check CORS settings in `backend/app/core/config.py`

## Production Deployment

See `infrastructure/docker-compose.prod.yml` for production configuration.

Key differences:
- Environment variables from secure vault
- SSL/TLS termination
- Persistent volumes for data
- Resource limits
- Health checks and monitoring

