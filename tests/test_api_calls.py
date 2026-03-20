import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch, MagicMock
from app.main import app


@pytest.fixture
def mock_beanie():
    """Mock beanie init so tests don't need a real MongoDB."""
    with patch("app.main.init_beanie", new_callable=AsyncMock), \
         patch("app.main.AsyncIOMotorClient"):
        yield


@pytest.mark.asyncio
async def test_list_calls_empty(mock_beanie):
    with patch("app.services.calls.Call") as MockCall:
        MockCall.find.return_value.skip.return_value.limit.return_value.sort.return_value.to_list = AsyncMock(return_value=[])
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.get("/api/calls")
        assert res.status_code == 200
        assert res.json() == []


@pytest.mark.asyncio
async def test_get_call_not_found(mock_beanie):
    with patch("app.services.calls.Call") as MockCall:
        MockCall.get = AsyncMock(return_value=None)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.get("/api/calls/64f1c2a3b5e8d12345678901")
        assert res.status_code == 404
