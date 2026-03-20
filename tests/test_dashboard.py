import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_dashboard_summary_empty():
    with patch("app.main.init_beanie", new_callable=AsyncMock), \
         patch("app.main.AsyncIOMotorClient"), \
         patch("app.api.dashboard.Call") as MockCall:
        MockCall.find.return_value.to_list = AsyncMock(return_value=[])
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.get("/api/dashboard/summary")
        assert res.status_code == 200
        data = res.json()
        assert data["total_calls"] == 0
        assert data["average_score"] == 0.0
