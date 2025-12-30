# Example Project Template

This is a **template project structure** to help you understand how to organize your own project.

## Directory Structure

```
example-project/
├── project_config.yaml    # Project configuration
├── pitch/                 # Pitch materials
│   └── one_liner.md      # Example pitch document
├── data-room/            # Investor data room documents
├── tech/                 # Technical documentation
├── legal/                # Legal documents
├── faqs/                 # Frequently asked questions
└── redlines/             # Project-specific redlines
    └── project_redlines.md
```

## How to Use This Template

1. **Copy this structure** for your own project:
   ```bash
   cp -r example-project your-project-name
   ```

2. **Update `project_config.yaml`** with your project details

3. **Replace example content** in `pitch/one_liner.md` with your actual pitch

4. **Add your documents** to the appropriate folders:
   - Add pitch materials to `pitch/`
   - Add data room documents to `data-room/`
   - Add technical docs to `tech/`
   - Add legal documents to `legal/`
   - Add FAQs to `faqs/`
   - Update redlines in `redlines/project_redlines.md`

5. **Load your knowledge base**:
   ```bash
   docker-compose exec backend python -m app.knowledge_base.loader
   ```

## Document Format

Documents should follow this format:

```markdown
# Document Title

[Your content here]

---
module_id: "document_id"
project: "your-project-name"
version: "2025-01-01"
status: "approved"
confidence: "verified"
```

## Next Steps

- See [BOILERPLATE_GUIDE.md](../../../../../../BOILERPLATE_GUIDE.md) for detailed instructions
- See [CONTRIBUTING.md](../../../../../../CONTRIBUTING.md) for development guidelines
- Remove this example project once you've created your own

