from fastapi import APIRouter
from collections import Counter
from app.models.call import Call, CallStatus
from app.models.dashboard import DashboardSummary, SentimentDistribution, KeywordCount, ScoreTrend

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def get_summary():
    calls = await Call.find(Call.status == CallStatus.complete).to_list()

    if not calls:
        return DashboardSummary()

    sentiments = Counter(c.analysis.sentiment for c in calls if c.analysis)
    scores = [c.analysis.overall_score for c in calls if c.analysis]
    durations = [c.metadata.duration_seconds for c in calls]
    action_items_total = sum(len(c.analysis.action_items) for c in calls if c.analysis)

    all_keywords: list[str] = []
    for c in calls:
        if c.analysis:
            all_keywords.extend(c.analysis.keywords)
    keyword_counts = Counter(all_keywords).most_common(10)

    return DashboardSummary(
        total_calls=len(calls),
        sentiment=SentimentDistribution(
            positive=sentiments.get("positive", 0),
            neutral=sentiments.get("neutral", 0),
            negative=sentiments.get("negative", 0),
        ),
        average_score=round(sum(scores) / len(scores), 2) if scores else 0.0,
        avg_duration_seconds=round(sum(durations) / len(durations), 1) if durations else 0.0,
        top_keywords=[KeywordCount(keyword=k, count=v) for k, v in keyword_counts],
        total_action_items=action_items_total,
    )


@router.get("/sentiment")
async def get_sentiment():
    calls = await Call.find(Call.status == CallStatus.complete).to_list()
    sentiments = Counter(c.analysis.sentiment for c in calls if c.analysis)
    return {
        "positive": sentiments.get("positive", 0),
        "neutral": sentiments.get("neutral", 0),
        "negative": sentiments.get("negative", 0),
    }


@router.get("/keywords")
async def get_keywords():
    calls = await Call.find(Call.status == CallStatus.complete).to_list()
    all_keywords: list[str] = []
    for c in calls:
        if c.analysis:
            all_keywords.extend(c.analysis.keywords)
    return [{"keyword": k, "count": v} for k, v in Counter(all_keywords).most_common(20)]


@router.get("/scores")
async def get_scores():
    calls = await Call.find(Call.status == CallStatus.complete).sort(+Call.created_at).to_list()
    return [
        ScoreTrend(
            date=c.created_at.strftime("%Y-%m-%d"),
            score=c.analysis.overall_score,
        )
        for c in calls if c.analysis
    ]
