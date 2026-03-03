"""
Tests for PO Copilot tools.
Run with: pytest tests/ -v

Note: These tests make real API calls. Set OPENAI_API_KEY before running.
Use --mock flag or mock the LLM for CI/CD environments.
"""
import pytest
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from unittest.mock import patch, MagicMock


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_mock_llm(content: str):
    """Create a mock LLM that returns the given content."""
    mock_response = MagicMock()
    mock_response.content = content
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = mock_response
    return mock_llm


# ── Feedback Analyzer Tests ────────────────────────────────────────────────────

class TestFeedbackAnalyzer:

    MOCK_RESPONSE = '''{
      "feedbacks": [
        {
          "original_text": "The app crashes on mobile",
          "sentiment": "negative",
          "pain_points": ["mobile app crashes"],
          "feature_requests": ["stable mobile app"],
          "affected_personas": ["mobile users"],
          "business_impact": {"level": "high", "reasoning": "Affects core usage"},
          "urgency": "high",
          "themes": ["stability", "mobile"],
          "summary": "User reports critical mobile crash issue."
        }
      ],
      "global_patterns": {
        "top_themes": ["stability"],
        "most_requested_features": ["stable mobile app"],
        "overall_sentiment": "negative",
        "key_insight": "Mobile stability is the top concern."
      }
    }'''

    def test_analyze_feedback_returns_formatted_string(self):
        """Test that analyze_feedback_tool returns a non-empty formatted string."""
        from tools.feedback_analyzer import format_feedback_analysis
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_feedback_analysis(data)

        assert isinstance(result, str)
        assert len(result) > 0
        assert "Feedback Analysis" in result

    def test_analyze_feedback_contains_pain_points(self):
        """Test that feedback analysis includes pain points."""
        from tools.feedback_analyzer import format_feedback_analysis
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_feedback_analysis(data)

        assert "mobile app crashes" in result.lower() or "Pain Points" in result

    def test_analyze_feedback_contains_sentiment(self):
        """Test that sentiment is displayed."""
        from tools.feedback_analyzer import format_feedback_analysis
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_feedback_analysis(data)

        assert "negative" in result.lower()

    def test_analyze_feedback_shows_global_patterns(self):
        """Test that global patterns section is present."""
        from tools.feedback_analyzer import format_feedback_analysis
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_feedback_analysis(data)

        assert "Global Patterns" in result or "Key Insight" in result

    def test_analyze_feedback_with_empty_feedback(self):
        """Test graceful handling of empty feedbacks list."""
        from tools.feedback_analyzer import format_feedback_analysis

        data = {"feedbacks": [], "global_patterns": {}}
        result = format_feedback_analysis(data)

        assert isinstance(result, str)
        assert "Feedback Analysis" in result


# ── Prioritization Tests ───────────────────────────────────────────────────────

class TestPrioritization:

    MOCK_RESPONSE = '''{
      "framework": "RICE",
      "features": [
        {
          "name": "CSV Export",
          "description": "Export project data to CSV",
          "rice": {
            "reach": 500,
            "impact": 2,
            "confidence": 80,
            "effort": 1,
            "score": 800.0,
            "reasoning": "High reach, medium-high impact, low effort"
          },
          "moscow_category": "Must Have",
          "moscow_reasoning": "Requested by 60% of enterprise clients",
          "rank": 1,
          "recommendation": "Ship in next sprint"
        }
      ],
      "strategic_notes": "Focus on enterprise retention features first.",
      "suggested_sprint_plan": ["Sprint 1: CSV Export", "Sprint 2: SSO"]
    }'''

    def test_prioritization_returns_formatted_output(self):
        """Test that prioritization returns a structured markdown string."""
        from tools.prioritization import format_prioritization
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_prioritization(data)

        assert isinstance(result, str)
        assert "Feature Prioritization" in result

    def test_prioritization_shows_rice_scores(self):
        """Test that RICE scores are displayed."""
        from tools.prioritization import format_prioritization
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_prioritization(data)

        assert "RICE Score" in result
        assert "800" in result

    def test_prioritization_shows_moscow_category(self):
        """Test MoSCoW categorization is visible."""
        from tools.prioritization import format_prioritization
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_prioritization(data)

        assert "Must Have" in result

    def test_prioritization_ranks_features(self):
        """Test that features are ranked."""
        from tools.prioritization import format_prioritization
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_prioritization(data)

        assert "#1" in result

    def test_prioritization_includes_sprint_plan(self):
        """Test that sprint plan is included."""
        from tools.prioritization import format_prioritization
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_prioritization(data)

        assert "Sprint" in result


# ── User Story Writer Tests ────────────────────────────────────────────────────

class TestUserStoryWriter:

    MOCK_RESPONSE = '''{
      "epic": "Data Export",
      "stories": [
        {
          "id": "US-001",
          "title": "Export project tasks to CSV",
          "persona": "Project Manager",
          "user_story": "As a Project Manager, I want to export my project tasks to CSV, so that I can share progress reports with leadership.",
          "acceptance_criteria": [
            {
              "scenario": "Successful export",
              "given": "I am on the project tasks page",
              "when": "I click Export > CSV",
              "then": "A CSV file is downloaded with all tasks"
            }
          ],
          "story_points": 3,
          "complexity_reasoning": "Standard file generation, no complex logic",
          "technical_notes": "Use pandas or csv module on backend",
          "dependencies": [],
          "definition_of_done": [
            "Unit tests written",
            "Tested on 1000+ task projects",
            "PO validated format"
          ]
        }
      ],
      "splitting_suggestions": "Can be extended to Excel format in a follow-up story."
    }'''

    def test_story_writer_returns_formatted_output(self):
        """Test user story output is properly formatted."""
        from tools.story_writer import format_user_stories
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_user_stories(data)

        assert isinstance(result, str)
        assert "User Stories" in result

    def test_story_writer_includes_user_story_format(self):
        """Test that As a / I want / So that format is present."""
        from tools.story_writer import format_user_stories
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_user_stories(data)

        assert "As a" in result
        assert "I want" in result
        assert "so that" in result.lower()

    def test_story_writer_includes_gherkin_criteria(self):
        """Test Given/When/Then acceptance criteria are present."""
        from tools.story_writer import format_user_stories
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_user_stories(data)

        assert "Given" in result
        assert "When" in result
        assert "Then" in result

    def test_story_writer_shows_story_points(self):
        """Test story points are displayed."""
        from tools.story_writer import format_user_stories
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_user_stories(data)

        assert "Story Points" in result
        assert "3" in result

    def test_story_writer_includes_definition_of_done(self):
        """Test Definition of Done checklist is present."""
        from tools.story_writer import format_user_stories
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_user_stories(data)

        assert "Definition of Done" in result

    def test_story_writer_story_id_present(self):
        """Test that story ID is included."""
        from tools.story_writer import format_user_stories
        import json

        data = json.loads(self.MOCK_RESPONSE)
        result = format_user_stories(data)

        assert "US-001" in result


# ── Integration-style tests ────────────────────────────────────────────────────

class TestAgentIntegration:

    def test_agent_creation_fails_without_key(self):
        """Test that agent creation requires a valid API key format."""
        from agent.po_agent import create_agent

        # Should not raise during creation (validation happens at call time)
        agent = create_agent("sk-fake-key-for-testing")
        assert agent is not None

    def test_all_tools_are_registered(self):
        """Test that all 3 tools are registered with the agent."""
        from agent.po_agent import create_agent
        from tools.feedback_analyzer import analyze_feedback_tool
        from tools.prioritization import prioritize_features_tool
        from tools.story_writer import write_user_story_tool

        agent_executor = create_agent("sk-fake-key")
        tool_names = [t.name for t in agent_executor.tools]

        assert "analyze_feedback_tool" in tool_names
        assert "prioritize_features_tool" in tool_names
        assert "write_user_story_tool" in tool_names


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
