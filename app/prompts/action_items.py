ACTION_ITEMS_PROMPT = """Extract all follow-up action items and tasks mentioned or implied in this sales call transcript.

Transcript:
{transcript}

Respond ONLY with valid JSON:
{{
  "action_items": ["action 1", "action 2", ...]
}}"""
