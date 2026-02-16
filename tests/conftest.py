"""Pytest configuration and fixtures."""
import pytest
from httpx import AsyncClient
from src.api.main import app

@pytest.fixture
async def client():
    """Create async test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
