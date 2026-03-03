# PO Copilot

AI-powered assistant for Product Owners — analyze client feedback, prioritize features, and write user stories.

Built with FastAPI, LangChain, GPT-4o, and Streamlit. Includes an on-demand LLM-as-a-Judge evaluation button.

---

## Project structure

```
po-agent-v3/
|
+-- main.py                   # FastAPI backend — 5 endpoints
+-- app.py                    # Streamlit chat interface
+-- requirements.txt
|
+-- agent/
|   +-- po_agent.py           # LangChain agent with memory (used by /chat)
|
+-- tools/
|   +-- feedback_analyzer.py  # Tool: client feedback analysis
|   +-- prioritization.py     # Tool: RICE scoring + MoSCoW framework
|   +-- story_writer.py       # Tool: user story generation
|
+-- judge/
|   +-- evaluator.py          # LLM-as-a-Judge (separate GPT-4o call)
|
+-- data/
|   +-- demo_scenarios.py     # Ready-to-use demo data for the presentation
|
+-- tests/
    +-- test_tools.py         # Unit tests for the three tools
```

---

## Architecture

```
Streamlit (app.py)
      |
      |  HTTP JSON  +  X-OpenAI-Api-Key header
      v
FastAPI (main.py)
      |
      +-- POST /feedback       --> tools/feedback_analyzer.py
      +-- POST /prioritization --> tools/prioritization.py
      +-- POST /stories        --> tools/story_writer.py
      +-- POST /chat           --> agent/po_agent.py
      |                              |
      |                        Automatically picks the right tool
      |
      +-- POST /judge          --> judge/evaluator.py
                                     |
                               Separate GPT-4o call (temperature=0)
                               Only triggered when the user clicks the button
```

The LangChain tools (`tools/`)
FastAPI wraps them into a clean HTTP API.
The judge is completely decoupled — it only runs on demand.

---

## Features

### Feedback Analysis
Extracts from raw text (email, ticket, survey):
- Sentiment, urgency, and business impact
- Pain points with severity levels
- Explicit and implicit feature requests
- Affected personas and recurring themes

### Feature Prioritization
- RICE score: Reach x Impact x Confidence / Effort
- MoSCoW category: Must Have / Should Have / Could Have / Won't Have
- Justification for every score
- Suggested sprint plan

### User Story Writing
- Standard format: "As a [persona], I want [goal], so that [benefit]"
- Gherkin acceptance criteria: Given / When / Then
- Story point estimation (Fibonacci scale)
- Definition of Done checklist

### Free-form Chat
The LangChain agent picks the right tool automatically based on the user's message.
Supports multi-step workflows in a single conversation (analyze -> prioritize -> write story).

### LLM-as-a-Judge
A button appears under every assistant response.
Clicking it sends the response to a dedicated `/judge` endpoint which evaluates it
using a separate GPT-4o call and returns a score, verdict, and improvement tips.

---

## LLM-as-a-Judge — how it works

```
User clicks "Evaluate this response"
      |
      v
POST /judge
      |
      v
judge/evaluator.py
  - Fresh LLM instance (never reuses the generator's instance)
  - temperature=0 for reproducible, deterministic scores
  - Returns: score (0-10), verdict, reasoning, improvements
      |
      v
Result displayed under the message
```

Output format:
```json
{
  "score": 8.5,
  "verdict": "excellent",
  "reasoning": "The analysis correctly identifies all pain points and maps them to business impact.",
  "improvements": [
    "Could mention the renewal risk more explicitly",
    "The affected persona could be more specific"
  ]
}
```

Verdict scale:
- excellent    >= 8.5
- good         >= 7.0
- acceptable   >= 5.5
- needs_revision < 5.5

---

## Getting started

### 1. Install dependencies

```bash
git clone <repo>
cd po-agent-v3
pip install -r requirements.txt
```

### 2. Set your API key

```bash
export OPENAI_API_KEY=sk-...
```

### 3. Start the API

```bash
uvicorn main:app --reload
```

- API running at: http://localhost:8000
- Auto-generated Swagger docs: http://localhost:8000/docs

### 4. Start the UI

```bash
streamlit run app.py
```

- Interface at: http://localhost:8501

---

## API endpoints

### GET /health
```bash
curl http://localhost:8000/health
```

### POST /feedback
```bash
curl -X POST http://localhost:8000/feedback \
  -H "X-OpenAI-Api-Key: sk-..." \
  -H "Content-Type: application/json" \
  -d '{"feedback_text": "No audit trail, blocking our SOC2 certification."}'
```

### POST /prioritization
```bash
curl -X POST http://localhost:8000/prioritization \
  -H "X-OpenAI-Api-Key: sk-..." \
  -H "Content-Type: application/json" \
  -d '{"features_input": "1. Audit log\n2. CSV export\n3. Dark mode\nContext: B2B SaaS, 3 devs, Q2"}'
```

### POST /stories
```bash
curl -X POST http://localhost:8000/stories \
  -H "X-OpenAI-Api-Key: sk-..." \
  -H "Content-Type: application/json" \
  -d '{"feature_description": "CSV export with date range and status filters for weekly reporting."}'
```

### POST /chat
```bash
curl -X POST http://localhost:8000/chat \
  -H "X-OpenAI-Api-Key: sk-..." \
  -H "Content-Type: application/json" \
  -d '{"message": "Analyze this feedback and write a user story for the top issue."}'
```

### POST /judge
```bash
curl -X POST http://localhost:8000/judge \
  -H "X-OpenAI-Api-Key: sk-..." \
  -H "Content-Type: application/json" \
  -d '{
    "input_text": "Write a user story for CSV export",
    "agent_output": "As a project manager, I want to export tasks to CSV..."
  }'
```

---

## Tests

```bash
pytest tests/ -v
```

Unit tests use LangChain mocks — no real API calls required.

---

## Demo tip

The **Full workflow** example button in the sidebar is the most impressive for a live demo:
it chains feedback analysis, feature prioritization, and user story writing in a single conversation.
After the response, click **Evaluate this response with LLM-as-a-Judge** to show the quality scoring in action.
