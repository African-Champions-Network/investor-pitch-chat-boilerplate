# Investor Pitch Chat

> **A boilerplate template for The African Champions Network**  
> Complete investor pitch chat implementation with RAG, evidence-based responses, and redline enforcement.

This project serves as a **demo and boilerplate** for building AI-powered investor pitch chat applications. Use it as a starting point for your own investor engagement platform.

## 📚 Documentation

- **[BOILERPLATE_GUIDE.md](BOILERPLATE_GUIDE.md)** - Step-by-step guide to customize this template
- **[SETUP.md](SETUP.md)** - Detailed setup instructions (Docker and local)
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Guidelines for using and customizing the boilerplate
- **[LICENSE](LICENSE)** - MIT License

## Project Structure

```
investor-pitch-chat/
├── backend/          # FastAPI backend
│   └── app/
│       └── knowledge_base/
│           └── structure/
│               └── projects/
│                   ├── example-project/  # Template project (use as reference)
│                   ├── buynbee/          # Example project (remove for your use)
│                   └── mirabilary/       # Example project (remove for your use)
├── frontend/         # Next.js frontend
└── infrastructure/   # Deployment configs
```

> **Note**: The repository includes example projects for demonstration. See [BOILERPLATE_GUIDE.md](BOILERPLATE_GUIDE.md) for instructions on removing them and setting up your own.

## 🚀 Getting Started

> **New to this boilerplate?** Check out [BOILERPLATE_GUIDE.md](BOILERPLATE_GUIDE.md) for a step-by-step guide on customizing this template for your project.

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+
- Node.js 18+
- DeepSeek API key

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Edit `.env` with your configuration:
- Add your `DEEPSEEK_API_KEY`
- Configure database URLs
- Set security keys

4. Start services:
```bash
docker-compose up -d
```

5. Initialize database:
```bash
docker-compose exec backend alembic upgrade head
```

6. Load knowledge base:
```bash
docker-compose exec backend python -m app.knowledge_base.loader
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Copy environment file:
```bash
cp .env.local.example .env.local
```

4. Start development server:
```bash
npm run dev
```

## Features

✅ Multi-project support with automatic detection  
✅ Evidence-based responses with citations  
✅ Redline enforcement to prevent overclaims  
✅ Confidence scoring (verified/directional/assumption/unknown)  
✅ Streaming responses for real-time feel  
✅ Audit logging for compliance  
✅ Investor tier access control  
✅ NDA gateway for sensitive information  
✅ WebSocket support for live chat  
✅ Docker deployment for easy setup  

## API Endpoints

- `POST /api/v1/chat` - Send chat message
- `WS /ws/chat` - WebSocket streaming chat
- `GET /api/v1/projects` - Get available projects
- `POST /api/v1/documents/upload` - Upload document

## Adding a New Project

> **Note**: The repository includes example projects (`buynbee`, `mirabilary`) for demonstration. Remove these and add your own projects.

1. Create project folder in `backend/app/knowledge_base/structure/projects/`
2. Add `project_config.yaml` (see `example-project/` for template)
3. Add documents in standard folder structure:
   - `pitch/` - Pitch materials
   - `data-room/` - Data room documents
   - `tech/` - Technical documentation
   - `legal/` - Legal documents
   - `faqs/` - Frequently asked questions
   - `redlines/` - Project-specific redlines
4. Run knowledge base loader

See [BOILERPLATE_GUIDE.md](BOILERPLATE_GUIDE.md) for detailed instructions.

## Development

### Running Tests
```bash
cd backend
pytest
```

### Code Formatting
```bash
cd backend
black app/
```

## Production Deployment

See `infrastructure/docker-compose.prod.yml` for production configuration.

## About The African Champions Network

This boilerplate is provided as part of The African Champions Network initiative to support African entrepreneurs and startups in building world-class investor engagement tools.

## License

See [LICENSE](LICENSE) file for details.

