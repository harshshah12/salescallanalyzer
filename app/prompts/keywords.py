KEYWORDS_PROMPT = """Extract the top 10 most relevant business keywords or topics from this sales call transcript.

Transcript:
{transcript}

Respond ONLY with valid JSON:
{{
  "keywords": ["keyword1", "keyword2", ...]
}}"""
