from langchain_openai import ChatOpenAI

from config import MODEL_CONFIG, settings, AgentType


def get_llm(agent_type: AgentType):

    config = MODEL_CONFIG[agent_type]

    return ChatOpenAI(
    model=config["model"],
    api_key=settings.OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
)