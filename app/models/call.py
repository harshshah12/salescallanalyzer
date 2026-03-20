from beanie import Document
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CallStatus(str, Enum):
    pending = "pending"
    transcribing = "transcribing"
    analyzing = "analyzing"
    complete = "complete"
    failed = "failed"


class CallMetadata(BaseModel):
    agent_name: str = ""
    customer_name: str = ""
    duration_seconds: float = 0.0
    file_name: str = ""
    file_size_bytes: int = 0


class TranscriptSegment(BaseModel):
    speaker: str = "unknown"  # agent | customer
    start_time: float = 0.0
    end_time: float = 0.0
    text: str = ""


class Transcript(BaseModel):
    full_text: str = ""
    segments: List[TranscriptSegment] = []
    agent_talk_time_pct: float = 50.0
    customer_talk_time_pct: float = 50.0


class AgentScores(BaseModel):
    communication_clarity: int = 0
    politeness: int = 0
    business_knowledge: int = 0
    problem_handling: int = 0
    listening_ability: int = 0


class QuestionnaireItem(BaseModel):
    id: str = ""
    question: str
    asked: bool = False


class Observations(BaseModel):
    positive: List[str] = []
    negative: List[str] = []


class Analysis(BaseModel):
    summary: str = ""
    sentiment: str = "neutral"  # positive | neutral | negative
    overall_score: float = 0.0
    agent_scores: AgentScores = AgentScores()
    keywords: List[str] = []
    questionnaire: List[QuestionnaireItem] = []
    action_items: List[str] = []
    observations: Observations = Observations()


class Call(Document):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    status: CallStatus = CallStatus.pending
    metadata: CallMetadata = CallMetadata()
    transcript: Optional[Transcript] = None
    analysis: Optional[Analysis] = None

    class Settings:
        name = "calls"
