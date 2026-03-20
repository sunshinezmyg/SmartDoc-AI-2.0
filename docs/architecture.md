# Architecture

SmartDoc AI 2.0 uses a multi-agent orchestration pattern powered by **LangGraph**.

## Components

### Orchestration (LangGraph)
- **Planner Agent**: Generates document outlines based on user topics.
- **Researcher Agent**: Retrieves relevant information from the web/knowledge base.
- **Writer Agent**: Produces document content blocks (text, tables, formulas).
- **Formatter Agent**: Transforms content blocks into a structured `DocumentSpec`.
- **Illustrator Agent**: Generates and inserts images based on document content.

### Document Engine
The `DocRenderer` handles the physical rendering of the `DocumentSpec` into a Microsoft Word (.docx) file, ensuring enterprise-grade typography.

### Core
- `config.py`: Centralized configuration using Pydantic Settings.
- `logger.py`: Standardized logging.
- `exceptions.py`: Application-specific exceptions.
- `constants.py`: Reusable constants.
