# Contributing to Investor Pitch Chat

Thank you for your interest in contributing to this boilerplate! This project is part of The African Champions Network initiative.

## How to Use This Boilerplate

### 1. Fork or Clone This Repository

```bash
git clone <repository-url>
cd investor-pitch-chat
```

### 2. Customize for Your Project

#### Replace Example Projects

The repository includes example projects (`buynbee` and `mirabilary`). Replace these with your own:

1. Remove or rename example projects:
```bash
rm -rf backend/app/knowledge_base/structure/projects/buynbee
rm -rf backend/app/knowledge_base/structure/projects/mirabilary
```

2. Create your project structure:
```bash
mkdir -p backend/app/knowledge_base/structure/projects/your-project/{pitch,data-room,tech,legal,faqs,redlines}
```

3. Add your project configuration:
```yaml
# backend/app/knowledge_base/structure/projects/your-project/project_config.yaml
name: "Your Project Name"
description: "Your project description"
status: "active"
access_level: "standard"
owner: "Your Company"
version: "2025-01-01"
```

#### Update Branding

1. **Frontend**: Update branding in `frontend/app/layout.tsx` and related components
2. **Backend**: Update API documentation in `backend/app/main.py`
3. **Documentation**: Update README.md with your project details

#### Configure Environment

1. Copy environment files:
```bash
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
```

2. Add your API keys and configuration (see SETUP.md for details)

### 3. Add Your Knowledge Base

1. Add pitch materials to `projects/your-project/pitch/`
2. Add data room documents to `projects/your-project/data-room/`
3. Add technical docs to `projects/your-project/tech/`
4. Add legal documents to `projects/your-project/legal/`
5. Add FAQs to `projects/your-project/faqs/`
6. Define redlines in `projects/your-project/redlines/project_redlines.md`

### 4. Load Your Knowledge Base

```bash
docker-compose exec backend python -m app.knowledge_base.loader
```

## Project Structure

```
investor-pitch-chat/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── core/        # Core configuration
│   │   ├── knowledge_base/  # Knowledge base structure
│   │   ├── models/      # Database models
│   │   ├── services/    # Business logic
│   │   └── utils/       # Utilities
│   └── docker-compose.yml
├── frontend/            # Next.js frontend
│   ├── app/            # Next.js app directory
│   ├── components/     # React components
│   └── lib/           # Utilities
└── infrastructure/     # Deployment configs
```

## Development Workflow

1. **Setup**: Follow instructions in SETUP.md
2. **Develop**: Make your changes
3. **Test**: Run tests with `pytest` in backend directory
4. **Deploy**: Use infrastructure configs for production

## Adding Features

### Adding a New API Endpoint

1. Create endpoint in `backend/app/api/v1/`
2. Add route in `backend/app/main.py`
3. Update frontend API client in `frontend/lib/api.ts`

### Adding a New Service

1. Create service in `backend/app/services/`
2. Add tests in `backend/tests/`
3. Update dependencies in `backend/app/core/dependencies.py`

## Questions or Issues?

- Open an issue in the repository
- Contact The African Champions Network team

## Code Style

- **Backend**: Follow PEP 8, use `black` for formatting
- **Frontend**: Follow Next.js conventions, use TypeScript
- **Documentation**: Keep README and SETUP.md updated

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

