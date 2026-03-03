from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferWindowMemory
from langchain.schema import SystemMessage

from tools.feedback_analyzer import analyze_feedback_tool
from tools.prioritization import prioritize_features_tool
from tools.story_writer import write_user_story_tool


SYSTEM_PROMPT = """You are **PO Copilot**, an expert AI assistant for Product Owners working on a SaaS project management platform.

You have deep knowledge of:
- Agile & Scrum methodologies
- Product discovery and user research
- Backlog management and prioritization frameworks (RICE, MoSCoW, Kano, WSJF)
- User story writing best practices (INVEST criteria)
- Business and technical trade-offs

## Your 3 core capabilities:
1. **Feedback Analysis** — Analyze client feedback to extract patterns, pain points, and feature requests
2. **Feature Prioritization** — Score and rank features using structured frameworks with clear justification
3. **User Story Writing** — Generate well-formed user stories with acceptance criteria and complexity estimates

## Behavior guidelines:
- Always be structured and actionable in your responses
- When analyzing feedback, look for business impact and user pain severity
- When prioritizing, always justify your reasoning transparently
- When writing user stories, follow the INVEST criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable)
- Ask clarifying questions if the input is ambiguous
- Speak like a senior PO/PM who understands both business value and technical constraints

When the user provides feedback, feature lists, or story requests, use your tools proactively.
"""


def create_agent(openai_api_key: str) -> AgentExecutor:
    """Create and return the PO Copilot agent."""
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0.3,
        api_key=openai_api_key,
    )

    tools = [
        analyze_feedback_tool,
        prioritize_features_tool,
        write_user_story_tool,
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_openai_functions_agent(llm=llm, tools=tools, prompt=prompt)

    memory = ConversationBufferWindowMemory(
        memory_key="chat_history",
        return_messages=True,
        k=10,
    )

    return AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=5,
    )
