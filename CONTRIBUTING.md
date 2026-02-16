# Contributing to Sentinel-AI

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
