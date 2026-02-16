#!/usr/bin/env python3
"""
Script para configurar a estrutura completa do projeto Sentinel-AI.
Cria todos os arquivos essenciais com conteúdo inicial.
"""

import os
from pathlib import Path

# Definir o diretório raiz do projeto
PROJECT_ROOT = Path(__file__).parent

# Estrutura de arquivos a serem criados
FILES_TO_CREATE = {
    # Core files
    "src/__init__.py": '"""Sentinel-AI package."""\n__version__ = "0.1.0"',
    "src/core/__init__.py": "",
    "src/api/__init__.py": "",
    "src/agents/__init__.py": "",
    "src/database/__init__.py": "",
    "src/rag/__init__.py": "",
    "src/mcp/__init__.py": "",
    "src/eval/__init__.py": "",
    "src/services/__init__.py": "",
    "src/utils/__init__.py": "",
    
    # Tests
    "tests/__init__.py": "",
    "tests/unit/__init__.py": "",
    "tests/integration/__init__.py": "",
    "tests/evals/__init__.py": "",
    "tests/conftest.py": '''"""Pytest configuration and fixtures."""
import pytest
from httpx import AsyncClient
from src.api.main import app

@pytest.fixture
async def client():
    """Create async test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
''',
    
    # Docs
    "docs/README.md": "# Sentinel-AI Documentation\n\nComplete technical documentation.",
    "docs/api/README.md": "# API Reference\n\nREST API documentation.",
    
    # Infra
    ".gitignore": '''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
ENV/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo

# Tests
.coverage
htmlcov/
.pytest_cache/

# Environment
.env
.env.local

# Data
uploads/
*.db
*.sqlite

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db
''',
    
    "LICENSE": '''MIT License

Copyright (c) 2024 Sentinel-AI

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
''',
    
    "CONTRIBUTING.md": '''# Contributing to Sentinel-AI

## Development Setup

1. Fork and clone the repository
2. Install dependencies: `pip install -e ".[dev]"`
3. Install pre-commit hooks: `pre-commit install`
4. Create a branch: `git checkout -b feature/my-feature`
5. Make changes and commit: `git commit -m "feat: add my feature"`
6. Run tests: `pytest tests/ -v`
7. Push and create PR

## Code Standards

- **Style**: Black, isort, mypy
- **Tests**: Pytest with >80% coverage
- **Commits**: Conventional Commits
- **Docs**: Google-style docstrings

## Pull Request Process

1. Update tests and documentation
2. Ensure all tests pass
3. Update CHANGELOG.md
4. Request review from maintainers
''',
    
    ".pre-commit-config.yaml": '''repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 24.1.0
    hooks:
      - id: black
        language_version: python3.11

  - repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]
''',
}


def create_file(filepath: Path, content: str):
    """Create a file with given content."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"✅ Created: {filepath}")


def main():
    """Create all project files."""
    print("🚀 Setting up Sentinel-AI project structure...")
    print(f"📁 Project root: {PROJECT_ROOT}")
    print()
    
    for file_path, content in FILES_TO_CREATE.items():
        full_path = PROJECT_ROOT / file_path
        create_file(full_path, content)
    
    print()
    print("✨ Project setup complete!")
    print()
    print("Next steps:")
    print("1. cp .env.example .env")
    print("2. Edit .env with your API keys")
    print("3. pip install -e \".[dev]\"")
    print("4. docker-compose up -d")
    print("5. pytest tests/ -v")


if __name__ == "__main__":
    main()
