import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch

from app.main import app
from app.api.documents import limiter


@pytest.fixture
def reset_rate_limiter():
    limiter.reset()
    yield
    limiter.reset()


@pytest.mark.asyncio
async def test_query_rate_limit(reset_rate_limiter):
    """Requests exceeding the query limit should return HTTP 429."""

    mock_result = {
        "answer": "Test answer",
        "sources": []
    }

    with patch(
        "app.api.documents.query_document",
        new_callable=AsyncMock
    ) as mock_query:

        mock_query.return_value = mock_result

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:

            for _ in range(30):
                response = await client.post(
                    "/documents/query",
                    json={"question": "Test question"}
                )

                assert response.status_code == 200

            response = await client.post(
                "/documents/query",
                json={"question": "Test question"}
            )

            assert response.status_code == 429
            assert mock_query.call_count == 30