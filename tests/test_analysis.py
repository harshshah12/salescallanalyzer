import pytest
from unittest.mock import AsyncMock, patch
from app.services.analysis import analyze_transcript


MOCK_RESPONSE = {
    "sentiment": "positive",
    "reasoning": "test",
    "communication_clarity": 8,
    "politeness": 9,
    "business_knowledge": 7,
    "problem_handling": 8,
    "listening_ability": 7,
    "overall_score": 7.8,
    "justification": "test",
    "keywords": ["budget", "delivery"],
    "action_items": ["Send quote"],
    "results": [{"question": "Budget Discussion", "asked": True}],
    "summary": "Test summary.",
    "positive": ["Good tone"],
    "negative": ["Missed follow-up"],
}


@pytest.mark.asyncio
async def test_analyze_transcript():
    with patch("app.services.analysis._chat", new_callable=AsyncMock) as mock_chat:
        mock_chat.return_value = MOCK_RESPONSE
        result = await analyze_transcript("Agent: Hello. Customer: Hi there.")

    assert result.sentiment == "positive"
    assert result.overall_score == 7.8
    assert result.agent_scores.communication_clarity == 8
    assert "budget" in result.keywords
