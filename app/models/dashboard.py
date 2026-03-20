from pydantic import BaseModel
from typing import List, Dict


class SentimentDistribution(BaseModel):
    positive: int = 0
    neutral: int = 0
    negative: int = 0


class KeywordCount(BaseModel):
    keyword: str
    count: int


class DashboardSummary(BaseModel):
    total_calls: int = 0
    sentiment: SentimentDistribution = SentimentDistribution()
    average_score: float = 0.0
    avg_duration_seconds: float = 0.0
    top_keywords: List[KeywordCount] = []
    total_action_items: int = 0


class ScoreTrend(BaseModel):
    date: str
    score: float
