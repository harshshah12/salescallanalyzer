AGENT_SCORING_PROMPT = """You are a sales performance coach. Score the agent in this call transcript across 5 dimensions (1-10 each).

Transcript:
{transcript}

Scoring dimensions:
- communication_clarity: Clear, concise, easy to understand
- politeness: Respectful, empathetic, professional tone
- business_knowledge: Product and industry expertise
- problem_handling: Objection handling, calm and logical
- listening_ability: Space given to the customer to speak

Respond ONLY with valid JSON:
{{
  "communication_clarity": <1-10>,
  "politeness": <1-10>,
  "business_knowledge": <1-10>,
  "problem_handling": <1-10>,
  "listening_ability": <1-10>,
  "overall_score": <0.0-10.0>,
  "justification": "brief explanation"
}}"""
