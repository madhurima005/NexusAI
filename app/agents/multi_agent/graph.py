from functools import lru_cache

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.initializer import (
    initialize_task
)

from app.agents.multi_agent.supervisor import (
    supervisor_node
)

from app.agents.multi_agent.routing import (
    route_supervisor
)

from app.agents.multi_agent.research import (
    research_node
)

from app.agents.multi_agent.analysis import (
    analysis_node
)

from app.agents.multi_agent.verification import (
    verification_node
)

from app.agents.multi_agent.finalizer import (
    finalizer_node
)

from app.agents.multi_agent.checkpoint import (
    get_multi_agent_checkpointer
)

def build_multi_agent_graph(
    checkpointer=None
):

    graph = StateGraph(MultiAgentState)

    # Register nodes

    graph.add_node(
        "initialize",
        initialize_task
    )

    graph.add_node(
        "supervisor",
        supervisor_node
    )

    graph.add_node(
        "research",
        research_node
    )

    graph.add_node(
        "analysis",
        analysis_node
    )

    graph.add_node(
        "verification",
        verification_node
    )

    graph.add_node(
        "finalizer",
        finalizer_node
    )

    # Entry point

    graph.add_edge(
        START,
        "initialize"
    )

    graph.add_edge(
        "initialize",
        "supervisor"
    )

    # Dynamic routing

    graph.add_conditional_edges(

        "supervisor",

        route_supervisor,

        {
            "research": "research",

            "analysis": "analysis",

            "verification": "verification",

            "finish": "finalizer"
        }
    )

    # Specialist return paths

    graph.add_edge(
        "research",
        "supervisor"
    )

    graph.add_edge(
        "analysis",
        "supervisor"
    )

    graph.add_edge(
        "verification",
        "supervisor"
    )

    # Exit point

    graph.add_edge(
        "finalizer",
        END
    )

    return graph.compile(
        checkpointer=checkpointer
    )

@lru_cache(maxsize=1)
def get_multi_agent():

    return build_multi_agent_graph(

        checkpointer=(
            get_multi_agent_checkpointer()
        )
    )