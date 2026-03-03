import json
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage


FEEDBACK_ANALYSIS_PROMPT = """You are an expert product analyst. Analyze the following client feedback and return a structured JSON analysis.

For each piece of feedback, extract:
1. **sentiment**: positive / neutral / negative / mixed
2. **pain_points**: list of specific problems mentioned
3. **feature_requests**: list of explicit or implicit feature requests
4. **affected_personas**: who is experiencing this (e.g., "project manager", "developer", "stakeholder")
5. **business_impact**: estimated impact level (low/medium/high) with reasoning
6. **urgency**: how urgent this seems (low/medium/high/critical)
7. **themes**: high-level thematic tags (e.g., "performance", "UX", "reporting", "collaboration")
8. **summary**: a 2-3 sentence executive summary

Return ONLY valid JSON in this exact structure:
{
  "feedbacks": [
    {
      "original_text": "...",
      "sentiment": "...",
      "pain_points": ["..."],
      "feature_requests": ["..."],
      "affected_personas": ["..."],
      "business_impact": {"level": "high", "reasoning": "..."},
      "urgency": "...",
      "themes": ["..."],
      "summary": "..."
    }
  ],
  "global_patterns": {
    "top_themes": ["..."],
    "most_requested_features": ["..."],
    "overall_sentiment": "...",
    "key_insight": "..."
  }
}"""


@tool
def analyze_feedback_tool(feedback_text: str) -> str:
    """
    Analyzes client feedback (emails, support tickets, comments) to extract:
    - Sentiment and pain points
    - Feature requests (explicit and implicit)
    - Affected user personas
    - Business impact and urgency levels
    - Common patterns and themes across multiple feedbacks

    Input: Raw feedback text (can be a single feedback or multiple separated by '---')
    Output: Structured analysis with patterns and prioritization signals
    """
    import os
    llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=os.environ.get("OPENAI_API_KEY"))

    messages = [
        SystemMessage(content=FEEDBACK_ANALYSIS_PROMPT),
        HumanMessage(content=f"Analyze this feedback:\n\n{feedback_text}")
    ]

    response = llm.invoke(messages)
    raw = response.content.strip()

    # Clean markdown code blocks if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        data = json.loads(raw)
        return format_feedback_analysis(data)
    except json.JSONDecodeError:
        return raw


def format_feedback_analysis(data: dict) -> str:
    """Format the JSON analysis into a readable markdown string."""
    lines = ["## 📊 Feedback Analysis\n"]

    for i, fb in enumerate(data.get("feedbacks", []), 1):
        sentiment_emoji = {"positive": "😊", "negative": "😞", "neutral": "😐", "mixed": "😕"}.get(fb.get("sentiment", ""), "")
        urgency_emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(fb.get("urgency", ""), "")

        lines.append(f"### Feedback #{i}")
        lines.append(f"**Sentiment:** {sentiment_emoji} {fb.get('sentiment', 'N/A').capitalize()}")
        lines.append(f"**Urgency:** {urgency_emoji} {fb.get('urgency', 'N/A').capitalize()}")
        lines.append(f"**Business Impact:** {fb.get('business_impact', {}).get('level', 'N/A').capitalize()} — {fb.get('business_impact', {}).get('reasoning', '')}")
        lines.append(f"**Affected Personas:** {', '.join(fb.get('affected_personas', []))}")
        lines.append(f"**Themes:** {', '.join([f'`{t}`' for t in fb.get('themes', [])])}")

        if fb.get("pain_points"):
            lines.append("\n**Pain Points:**")
            for pp in fb["pain_points"]:
                lines.append(f"  - {pp}")

        if fb.get("feature_requests"):
            lines.append("\n**Feature Requests Detected:**")
            for fr in fb["feature_requests"]:
                lines.append(f"  - ✨ {fr}")

        lines.append(f"\n**Summary:** {fb.get('summary', '')}\n")
        lines.append("---")

    # Global patterns
    patterns = data.get("global_patterns", {})
    if patterns:
        lines.append("\n## 🔍 Global Patterns")
        lines.append(f"**Overall Sentiment:** {patterns.get('overall_sentiment', 'N/A')}")
        lines.append(f"**Top Themes:** {', '.join(patterns.get('top_themes', []))}")
        lines.append(f"\n**Most Requested Features:**")
        for f in patterns.get("most_requested_features", []):
            lines.append(f"  - {f}")
        lines.append(f"\n💡 **Key Insight:** {patterns.get('key_insight', '')}")

    return "\n".join(lines)
