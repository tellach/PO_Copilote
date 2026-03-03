import json
import os
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage


STORY_WRITING_PROMPT = """You are an expert Agile coach and Product Owner with 10+ years of experience writing user stories.

Given a feature request or description, generate one or more complete user stories following best practices.

## User Story Standards:
- Format: "As a [persona], I want [goal], so that [benefit]"
- INVEST criteria: Independent, Negotiable, Valuable, Estimable, Small, Testable
- Each story should be completable in 1 sprint (ideally)

## Acceptance Criteria:
- Use Gherkin format: Given / When / Then
- Cover happy path + edge cases + error cases
- Be specific and testable

## Complexity Estimation (Story Points — Fibonacci):
1 = trivial (UI text change)
2 = very simple (small config)
3 = simple (standard CRUD)
5 = medium (some logic, API integration)
8 = complex (multiple components, business logic)
13 = very complex (architecture change, many unknowns)
21 = epic (must be split)

Return ONLY valid JSON:
{
  "epic": "...",
  "stories": [
    {
      "id": "US-001",
      "title": "...",
      "persona": "...",
      "user_story": "As a ..., I want ..., so that ...",
      "acceptance_criteria": [
        {
          "scenario": "...",
          "given": "...",
          "when": "...",
          "then": "..."
        }
      ],
      "story_points": 5,
      "complexity_reasoning": "...",
      "technical_notes": "...",
      "dependencies": ["..."],
      "definition_of_done": ["..."]
    }
  ],
  "splitting_suggestions": "..."
}"""


@tool
def write_user_story_tool(feature_description: str) -> str:
    """
    Generates complete, well-formed user stories from a feature description or request.

    For each story, produces:
    - Properly formatted user story (As a... I want... So that...)
    - Gherkin acceptance criteria (Given/When/Then) covering happy path and edge cases
    - Story point estimation with reasoning
    - Technical notes and dependencies
    - Definition of Done checklist

    Input: A feature description, e.g.:
    "Users need to be able to export their project data to CSV for reporting purposes"
    """
    llm = ChatOpenAI(model="gpt-4o", temperature=0.4, api_key=os.environ.get("OPENAI_API_KEY"))

    messages = [
        SystemMessage(content=STORY_WRITING_PROMPT),
        HumanMessage(content=f"Generate user stories for:\n\n{feature_description}")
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
        return format_user_stories(data)
    except json.JSONDecodeError:
        return raw


def format_user_stories(data: dict) -> str:
    """Format user stories into readable markdown."""
    lines = [f"## 📝 User Stories — Epic: {data.get('epic', 'Feature')}\n"]

    fibonacci_label = {1: "Trivial", 2: "Very Simple", 3: "Simple", 5: "Medium",
                       8: "Complex", 13: "Very Complex", 21: "Epic (split needed)"}

    for story in data.get("stories", []):
        sp = story.get("story_points", 0)
        sp_label = fibonacci_label.get(sp, "")

        lines.append(f"### {story.get('id', 'US-?')} — {story.get('title', '')}")
        lines.append(f"**Persona:** {story.get('persona', '')}\n")
        lines.append(f"> {story.get('user_story', '')}\n")
        lines.append(f"**Story Points:** `{sp}` — {sp_label}")
        lines.append(f"_{story.get('complexity_reasoning', '')}_\n")

        criteria = story.get("acceptance_criteria", [])
        if criteria:
            lines.append("#### ✅ Acceptance Criteria")
            for i, ac in enumerate(criteria, 1):
                lines.append(f"\n**Scenario {i}: {ac.get('scenario', '')}**")
                lines.append(f"- **Given** {ac.get('given', '')}")
                lines.append(f"- **When** {ac.get('when', '')}")
                lines.append(f"- **Then** {ac.get('then', '')}")

        dod = story.get("definition_of_done", [])
        if dod:
            lines.append("\n#### 🏁 Definition of Done")
            for item in dod:
                lines.append(f"- [ ] {item}")

        deps = story.get("dependencies", [])
        if deps and deps != [""]:
            lines.append(f"\n**Dependencies:** {', '.join(deps)}")

        if story.get("technical_notes"):
            lines.append(f"\n**Technical Notes:** _{story['technical_notes']}_")

        lines.append("\n---")

    if data.get("splitting_suggestions"):
        lines.append(f"\n## 🔪 Splitting Suggestions\n{data['splitting_suggestions']}")

    return "\n".join(lines)
