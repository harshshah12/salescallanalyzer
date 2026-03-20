import json
from tenacity import retry, stop_after_attempt, wait_exponential
from openai import AsyncOpenAI
from app.config import settings
from app.models.call import Analysis, AgentScores, QuestionnaireItem, Observations
from app.prompts.sentiment import SENTIMENT_PROMPT
from app.prompts.agent_scoring import AGENT_SCORING_PROMPT
from app.prompts.keywords import KEYWORDS_PROMPT
from app.prompts.action_items import ACTION_ITEMS_PROMPT
from app.prompts.questionnaire import QUESTIONNAIRE_PROMPT, DEFAULT_QUESTIONS
from app.utils.text_processing import clean_transcript, truncate_for_prompt

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def _chat(prompt: str) -> dict:
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model=settings.openai_chat_model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=settings.openai_max_tokens,
        temperature=settings.openai_temperature,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


async def _get_summary(transcript: str) -> str:
    prompt = f"""Summarize this sales call in 3-5 sentences covering purpose, key topics, and outcome.

Transcript:
{transcript}

Respond ONLY with valid JSON: {{"summary": "..."}}"""
    result = await _chat(prompt)
    return result.get("summary", "")


async def _get_observations(transcript: str) -> Observations:
    prompt = f"""Identify positive and negative behavioral observations from this sales call.

Transcript:
{transcript}

Respond ONLY with valid JSON:
{{
  "positive": ["observation 1", ...],
  "negative": ["observation 1", ...]
}}"""
    result = await _chat(prompt)
    return Observations(
        positive=result.get("positive", []),
        negative=result.get("negative", []),
    )


async def extract_names(full_text: str) -> dict:
    """Extract agent and customer names from the transcript."""
    prompt = f"""From this sales call transcript, identify the agent (sales rep) name and the customer name.
If a name is not clearly mentioned, return an empty string.

Transcript:
{full_text[:3000]}

Respond ONLY with valid JSON: {{"agent_name": "...", "customer_name": "..."}}"""
    result = await _chat(prompt)
    return {
        "agent_name": result.get("agent_name", ""),
        "customer_name": result.get("customer_name", ""),
    }


async def analyze_transcript(full_text: str) -> Analysis:
    """Run the full GPT-4o analysis pipeline on a transcript."""
    text = truncate_for_prompt(clean_transcript(full_text))

    # Run all analyses
    sentiment_data = await _chat(SENTIMENT_PROMPT.format(transcript=text))
    scoring_data = await _chat(AGENT_SCORING_PROMPT.format(transcript=text))
    keywords_data = await _chat(KEYWORDS_PROMPT.format(transcript=text))
    action_data = await _chat(ACTION_ITEMS_PROMPT.format(transcript=text))
    questions_str = "\n".join(f"- {q['id']}: {q['text']}" for q in DEFAULT_QUESTIONS)
    questionnaire_data = await _chat(QUESTIONNAIRE_PROMPT.format(transcript=text, questions=questions_str))
    summary = await _get_summary(text)
    observations = await _get_observations(text)

    agent_scores = AgentScores(
        communication_clarity=scoring_data.get("communication_clarity", 5),
        politeness=scoring_data.get("politeness", 5),
        business_knowledge=scoring_data.get("business_knowledge", 5),
        problem_handling=scoring_data.get("problem_handling", 5),
        listening_ability=scoring_data.get("listening_ability", 5),
    )

    questionnaire = [
        QuestionnaireItem(id=item.get("id", ""), question=item["question"], asked=item.get("asked", False))
        for item in questionnaire_data.get("results", [])
    ]

    return Analysis(
        summary=summary,
        sentiment=sentiment_data.get("sentiment", "neutral"),
        overall_score=float(scoring_data.get("overall_score", 5.0)),
        agent_scores=agent_scores,
        keywords=keywords_data.get("keywords", []),
        questionnaire=questionnaire,
        action_items=action_data.get("action_items", []),
        observations=observations,
    )
