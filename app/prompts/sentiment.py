SENTIMENT_PROMPT = """You are a sales call analyst. Analyze the following call transcript and classify the overall sentiment.

Transcript:
{transcript}

Respond ONLY with valid JSON in this exact format:
{{
  "sentiment": "positive" | "neutral" | "negative",
  "reasoning": "brief explanation"
}}"""
