# AGENTS.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

Sentinel-AI is a multi-agent back-office automation system for regulatory document processing. It uses LangGraph for agent orchestration, Anthropic Claude as the primary LLM, Weaviate for vector storage, and FastAPI for the API layer.

## Development Commands

### Setup
```bash
cp .env.example .env  # Configure environment variables
pip install -e ".[dev]"  # Install with dev dependencies
```

### Running the API
```bash
uvicorn src.api.main:app --reload --port 8000
# Or via Docker:
docker-compose up -d
```

### Testing
```bash
# Run all tests
pytest

# Run a single test file
pytest tests/test_example.py

# Run a single test function
pytest tests/test_example.py::test_function_name

# Run eval tests (LLM behavior tests)
pytest -m eval

# Run regression tests
pytest -m regression

# Run with coverage
pytest --cov=src --cov-report=term-missing
```

### Code Quality
```bash
# Formatting
black .
isort .

# Linting
ruff check .

# Type checking
mypy src/
```

## Architecture Overview

### Agent Pipeline
Documents flow through a LangGraph StateGraph:
1. **TriageAgent** - Classifies documents and routes to specialized agents
2. **ExtractionAgent** - Extracts structured data (fintech/healthcare/legal variants)
3. **ComplianceAgent** - Validates against regulatory rules via RAG
4. **ValidationAgent** - Cross-checks consistency and confidence
5. **DecisionAgent** - Final approval/rejection/escalation

### Key Files
- `base_agent.py` - Abstract base class all agents inherit from. Implements LLM invocation with retry, structured logging, and metadata tracking.
- `triage_agent.py` - First agent in pipeline; classifies document type/complexity and determines routing
- `config.py` - Pydantic Settings for all configuration (loaded from `.env`)
- `main.py` - FastAPI application entry point
- `conftest.py` - Pytest fixtures including async test client

### Creating New Agents
Inherit from `BaseAgent` and implement `_execute()`:
```python
from src.agents.base_agent import BaseAgent

class MyAgent(BaseAgent):
    SYSTEM_PROMPT = "Your system prompt here"
    
    def __init__(self):
        super().__init__(
            agent_name="my_agent",
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.0,
        )
    
    async def _execute(self, input_data, context=None):
        messages = self._create_messages(user_message, context)
        response = await self._invoke_llm(messages)
        # Parse and return result
```

Then add to the LangGraph workflow and create corresponding tests.

### RAG Pipeline
- Hybrid search (semantic + BM25) via Weaviate with alpha=0.7
- Cohere reranking for top-K refinement
- Semantic chunking preserves document structure

## Code Conventions

- Use `async/await` for all I/O operations
- Agents must be idempotent and return confidence scores
- All agent failures should gracefully degrade to `human_review`
- Structured logging with `extra={}` dict for queryable fields
- JSON mode outputs from LLMs - parse with fallback handling

## Environment Variables

Required in `.env`:
- `ANTHROPIC_API_KEY` - Claude API key
- `COHERE_API_KEY` - For reranking
- `SECRET_KEY` - JWT signing

Optional:
- `LANGSMITH_API_KEY` - Enable LangSmith tracing
- `SENTRY_DSN` - Error monitoring

## Additional Documentation

- `ARCHITECTURE.md` - Detailed technical architecture and ADRs
- `QUICKSTART.md` - Getting started guide
- `DEPLOYMENT.md` - Production deployment instructions
