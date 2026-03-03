"""
LLM-as-a-Judge
==============
A separate GPT-4o call (temperature=0) evaluates the quality of an agent output.
Kept intentionally simple for a POC — one score, one verdict, a few improvement tips.
"""
import json
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage


class JudgeResult(BaseModel):
    score: float             # 0 to 10
    verdict: str             # excellent / good / acceptable / needs_revision
    reasoning: str           # short explanation of the score
    improvements: list[str]  # concrete actionable suggestions


async def evaluate(input_text: str, agent_output: str, api_key: str) -> JudgeResult:
    """
    Evaluate the quality of an agent response using a separate LLM call.

    Key design choices:
    - Always a SEPARATE call from the generator to avoid self-evaluation bias
    - temperature=0 for deterministic, reproducible scores
    - Simple single-score output (no complex weighted rubrics for a POC)
    """
    # Use a fresh LLM instance — never reuse the generator's instance
    llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=api_key)

    prompt = f"""You are an expert Product Owner evaluator. Rate the quality of this AI agent response.

User input: {input_text}
Agent response: {agent_output}

Return ONLY this JSON (no markdown, no extra text):
{{
  "score": 8.5,
  "verdict": "excellent",
  "reasoning": "Short explanation of the score in 1-2 sentences",
  "improvements": ["concrete suggestion 1", "concrete suggestion 2"]
}}

Verdict scale: excellent (>=8.5) / good (>=7.0) / acceptable (>=5.5) / needs_revision (<5.5)"""

    response = llm.invoke([HumanMessage(content=prompt)])

    # Strip markdown code blocks if the model wraps the JSON
    raw = response.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    return JudgeResult(**json.loads(raw.strip()))
