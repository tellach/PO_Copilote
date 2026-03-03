import json
import os
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage


PRIORITIZATION_PROMPT = """You are a senior Product Manager with expertise in feature prioritization.

Given a list of features or requests, apply the requested framework (RICE or MoSCoW) and return a structured JSON.

## RICE Framework:
- **Reach**: How many users will this impact per quarter? (number estimate)
- **Impact**: How much will it improve experience? (0.25=minimal, 0.5=low, 1=medium, 2=high, 3=massive)
- **Confidence**: How confident are we in our estimates? (percentage: 50-100%)
- **Effort**: Person-months to build (estimate)
- **RICE Score** = (Reach × Impact × Confidence) / Effort

## MoSCoW Framework:
- **Must Have**: Critical for launch / compliance / core value
- **Should Have**: Important but not vital
- **Could Have**: Nice to have, if time permits
- **Won't Have**: Out of scope for now

Return ONLY valid JSON:
{
  "framework": "RICE" or "MoSCoW",
  "features": [
    {
      "name": "...",
      "description": "...",
      "rice": {
        "reach": 0,
        "impact": 0,
        "confidence": 0,
        "effort": 0,
        "score": 0,
        "reasoning": "..."
      },
      "moscow_category": "Must Have | Should Have | Could Have | Won't Have",
      "moscow_reasoning": "...",
      "rank": 1,
      "recommendation": "..."
    }
  ],
  "strategic_notes": "...",
  "suggested_sprint_plan": ["..."]
}"""


@tool
def prioritize_features_tool(features_input: str) -> str:
    """
    Prioritizes a list of features using RICE scoring and MoSCoW framework.

    Provide features as a list, optionally with context about the product/users.
    The tool will:
    - Score each feature with RICE (Reach, Impact, Confidence, Effort)
    - Categorize with MoSCoW (Must/Should/Could/Won't)
    - Rank and justify all recommendations
    - Suggest a sprint plan order

    Input format: List of features with optional context, e.g.:
    "Feature 1: SSO Login, Feature 2: Dark mode, Feature 3: CSV export
    Context: B2B SaaS, 500 business clients, 3 devs"
    """
    llm = ChatOpenAI(model="gpt-4o", temperature=0.2, api_key=os.environ.get("OPENAI_API_KEY"))

    messages = [
        SystemMessage(content=PRIORITIZATION_PROMPT),
        HumanMessage(content=f"Prioritize these features:\n\n{features_input}")
    ]

    response = llm.invoke(messages)
    raw = response.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        data = json.loads(raw)
        return format_prioritization(data)
    except json.JSONDecodeError:
        return raw


def format_prioritization(data: dict) -> str:
    """Format prioritization results into readable markdown."""
    lines = ["## 🎯 Feature Prioritization\n"]

    moscow_emoji = {
        "Must Have": "🔴",
        "Should Have": "🟠",
        "Could Have": "🟡",
        "Won't Have": "⚪"
    }

    features = sorted(data.get("features", []), key=lambda x: x.get("rank", 99))

    for feat in features:
        rank = feat.get("rank", "?")
        name = feat.get("name", "Unknown")
        moscow = feat.get("moscow_category", "")
        emoji = moscow_emoji.get(moscow, "")

        lines.append(f"### #{rank} — {name} {emoji} `{moscow}`")
        lines.append(f"_{feat.get('description', '')}_\n")

        rice = feat.get("rice", {})
        if rice:
            score = rice.get("score", 0)
            lines.append(f"**RICE Score: {score:.1f}**")
            lines.append(f"| Reach | Impact | Confidence | Effort |")
            lines.append(f"|-------|--------|------------|--------|")
            lines.append(f"| {rice.get('reach', 0)} users | {rice.get('impact', 0)} | {rice.get('confidence', 0)}% | {rice.get('effort', 0)} person-months |")
            lines.append(f"\n_RICE Reasoning: {rice.get('reasoning', '')}_")

        if feat.get("moscow_reasoning"):
            lines.append(f"\n_MoSCoW Reasoning: {feat['moscow_reasoning']}_")

        if feat.get("recommendation"):
            lines.append(f"\n💬 **Recommendation:** {feat['recommendation']}")

        lines.append("\n---")

    if data.get("strategic_notes"):
        lines.append(f"\n## 🧭 Strategic Notes\n{data['strategic_notes']}")

    sprint_plan = data.get("suggested_sprint_plan", [])
    if sprint_plan:
        lines.append("\n## 📅 Suggested Sprint Order")
        for i, item in enumerate(sprint_plan, 1):
            lines.append(f"{i}. {item}")

    return "\n".join(lines)
