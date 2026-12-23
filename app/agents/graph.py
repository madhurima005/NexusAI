from functools import lru_cache

from langchain_core.messages import SystemMessage

from langgraph.graph import (
    StateGraph,
    START
)

from langgraph.prebuilt import (
    ToolNode,
    tools_condition
)

from app.agents.state import AgentState

from app.agents.prompts import SYSTEM_PROMPT

from app.agents.llm import get_llm

from app.agents.checkpoint import get_checkpointer

from app.agents.tools.rag_tool import rag_tool


tools = [
    rag_tool
]


@lru_cache(maxsize=1)
def get_llm_with_tools():

    return get_llm().bind_tools(tools)


def chat_node(state: AgentState):

    messages = [

        SystemMessage(
            content=SYSTEM_PROMPT
        ),

        *state["messages"]
    ]

    response = get_llm_with_tools().invoke(
        messages
    )

    return {
        "messages": [response]
    }


@lru_cache(maxsize=1)
def get_agent():

    graph = StateGraph(AgentState)

    graph.add_node(
        "chat_node",
        chat_node
    )

    graph.add_node(
        "tools",
        ToolNode(tools)
    )

    graph.add_edge(
        START,
        "chat_node"
    )

    graph.add_conditional_edges(
        "chat_node",
        tools_condition
    )

    graph.add_edge(
        "tools",
        "chat_node"
    )

    return graph.compile(
        checkpointer=get_checkpointer()
    )