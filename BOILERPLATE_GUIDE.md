# Boilerplate Usage Guide

This guide will help you quickly set up and customize this boilerplate for your own investor pitch chat application.

## Quick Start

### 1. Initial Setup

```bash
# Clone the repository
git clone <repository-url>
cd investor-pitch-chat

# Setup backend
cd backend
cp .env.example .env
# Edit .env and add your DEEPSEEK_API_KEY

# Setup frontend
cd ../frontend
cp .env.local.example .env.local

# Start services
cd ../backend
docker-compose up -d

# Initialize database
docker-compose exec backend alembic upgrade head
```

### 2. Remove Example Projects

The boilerplate includes example projects. Remove them before adding your own:

```bash
# Remove example projects
rm -rf backend/app/knowledge_base/structure/projects/buynbee
rm -rf backend/app/knowledge_base/structure/projects/mirabilary
```

### 3. Create Your First Project

```bash
# Create project structure
mkdir -p backend/app/knowledge_base/structure/projects/my-startup/{pitch,data-room,tech,legal,faqs,redlines}
```

Create `project_config.yaml`:

```yaml
name: "My Startup"
description: "Brief description of your startup"
status: "active"
access_level: "standard"
owner: "Your Company Name"
version: "2025-01-01"
```

### 4. Add Your Content

#### Pitch Materials (`pitch/`)

Add your pitch documents:
- `one_liner.md` - Your one-line pitch
- `executive_summary.md` - Executive summary
- `problem_solution.md` - Problem and solution
- `market_opportunity.md` - Market analysis
- `business_model.md` - Business model
- `traction.md` - Traction and milestones

#### Data Room (`data-room/`)

Add investor data room documents:
- Financial statements
- Cap table
- Customer contracts
- Market research

#### Technical Documentation (`tech/`)

Add technical documentation:
- Architecture overview
- Technology stack
- API documentation
- System design

#### Legal Documents (`legal/`)

Add legal documents:
- Terms of service
- Privacy policy
- IP documentation
- Regulatory compliance

#### FAQs (`faqs/`)

Create FAQ documents:
- `general_faqs.md` - General questions
- `technical_faqs.md` - Technical questions
- `investment_faqs.md` - Investment-related questions

#### Redlines (`redlines/`)

Create `project_redlines.md` to define what the AI should NOT claim:

```markdown
# Project Redlines

## Metrics
- Never claim specific revenue numbers without data-room evidence
- Do not mention customer names without NDA clearance

## Competitive Claims
- Do not make direct comparisons to competitors without nuance
- Focus on unique value proposition

## Technical Claims
- Do not promise specific feature delivery dates
- Architecture claims must reference tech documentation
```

### 5. Load Your Knowledge Base

```bash
docker-compose exec backend python -m app.knowledge_base.loader
```

### 6. Customize Branding

#### Frontend Branding

Update `frontend/app/layout.tsx`:

```tsx
export const metadata = {
  title: 'Your Startup - Investor Chat',
  description: 'AI-powered investor engagement platform',
}
```

#### Backend API Documentation

Update `backend/app/main.py`:

```python
app = FastAPI(
    title="Your Startup API",
    description="Investor pitch chat API",
    version="1.0.0",
)
```

### 7. Configure Access Control

Update investor tiers in `backend/app/core/config.py` if needed:

```python
INVESTOR_TIERS = {
    "standard": ["read"],
    "premium": ["read", "data_room"],
    "strategic": ["read", "data_room", "tech"],
}
```

### 8. Test Your Setup

1. Start frontend: `cd frontend && npm run dev`
2. Open http://localhost:3000
3. Select your project from the dropdown
4. Ask a question about your startup
5. Verify responses include citations and respect redlines

## Customization Checklist

- [ ] Removed example projects
- [ ] Created your project structure
- [ ] Added project configuration
- [ ] Added pitch materials
- [ ] Added data room documents (if applicable)
- [ ] Added technical documentation
- [ ] Added legal documents
- [ ] Created FAQs
- [ ] Defined project redlines
- [ ] Loaded knowledge base
- [ ] Updated frontend branding
- [ ] Updated backend API documentation
- [ ] Configured environment variables
- [ ] Tested chat functionality

## Advanced Customization

### Custom LLM Provider

To use a different LLM provider, update `backend/app/services/deepseek_service.py` or create a new service following the same interface.

### Custom Vector Store

To use a different vector database, update `backend/app/services/vector_store.py`.

### Custom UI Components

Frontend components are in `frontend/components/`. Customize:
- `ChatWindow.tsx` - Main chat interface
- `Message.tsx` - Message display
- `Citation.tsx` - Citation display
- `ProjectSelector.tsx` - Project selection

## Production Deployment

See `infrastructure/docker-compose.prod.yml` for production configuration.

Key steps:
1. Set secure environment variables
2. Configure SSL/TLS
3. Set up persistent storage
4. Configure monitoring
5. Set resource limits

## Support

For questions or issues:
- Check SETUP.md for detailed setup instructions
- Review CONTRIBUTING.md for development guidelines
- Open an issue in the repository

## Next Steps

1. Add more projects as needed
2. Customize the UI to match your brand
3. Integrate with your existing systems
4. Add authentication/authorization
5. Set up monitoring and analytics
6. Deploy to production

