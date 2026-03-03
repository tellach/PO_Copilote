import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from tools.feedback_analyzer import analyze_feedback_tool
from tools.prioritization import prioritize_features_tool
from tools.story_writer import write_user_story_tool
from judge.evaluator import evaluate

app = FastAPI(title="PO Copilot API", version="1.0.0")


# ── Request models ────────────────────────────────────────────────────────────

class FeedbackRequest(BaseModel):
    feedback_text: str

class PrioritizationRequest(BaseModel):
    features_input: str

class StoryRequest(BaseModel):
    feature_description: str

class ChatRequest(BaseModel):
    message: str

class JudgeRequest(BaseModel):
    input_text: str    # original user input sent to the agent
    agent_output: str  # agent response to evaluate


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/feedback")
def analyze_feedback(request: FeedbackRequest, x_openai_api_key: str = Header(...)):
    """Analyze client feedback using the LangChain tool."""
    os.environ["OPENAI_API_KEY"] = x_openai_api_key
    try:
        return {"result": analyze_feedback_tool.invoke(request.feedback_text)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/prioritization")
def prioritize_features(request: PrioritizationRequest, x_openai_api_key: str = Header(...)):
    """Prioritize features using RICE scoring and MoSCoW framework."""
    os.environ["OPENAI_API_KEY"] = x_openai_api_key
    try:
        return {"result": prioritize_features_tool.invoke(request.features_input)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/stories")
def write_stories(request: StoryRequest, x_openai_api_key: str = Header(...)):
    """Generate user stories with Gherkin acceptance criteria and story points."""
    os.environ["OPENAI_API_KEY"] = x_openai_api_key
    try:
        return {"result": write_user_story_tool.invoke(request.feature_description)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
def chat(request: ChatRequest, x_openai_api_key: str = Header(...)):
    """Free-form chat with the LangChain agent — it picks the right tool automatically."""
    os.environ["OPENAI_API_KEY"] = x_openai_api_key
    from agent.po_agent import create_agent
    try:
        agent = create_agent(x_openai_api_key)
        result = agent.invoke({"input": request.message})
        return {"response": result.get("output", "")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/judge")
async def judge(request: JudgeRequest, x_openai_api_key: str = Header(...)):
    """
    LLM-as-a-Judge endpoint.
    Called only when the user explicitly clicks the evaluate button in the UI.
    Uses a separate GPT-4o call at temperature=0 to score the agent output.
    """
    try:
        result = await evaluate(
            input_text=request.input_text,
            agent_output=request.agent_output,
            api_key=x_openai_api_key,
        )
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
