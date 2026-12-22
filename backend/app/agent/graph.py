from langgraph.graph import END, START, StateGraph

from app.agent.nodes import MAX_CALLS, Nodes
from app.agent.state import AgentState


def invoke(nodes: Nodes):
    graph = StateGraph(AgentState)
    graph.add_node("plan", nodes.plan)
    graph.add_node("act", nodes.act)
    graph.add_node("observe", nodes.observe)
    graph.add_edge(START, "plan")
    graph.add_conditional_edges(
        "plan", lambda state: END if state["final_response"] else "act"
    )
    graph.add_edge("act", "observe")
    graph.add_conditional_edges(
        "observe", lambda state: "plan" if state["repeat"] else END
    )
    initial: AgentState = {
        "user_id": nodes.actor.id,
        "message": nodes.run.message,
        "intent": "",
        "tool_calls": [],
        "tool_results": [],
        "retrieved_documents": [],
        "final_response": "",
        "repeat": False,
    }
    return graph.compile().invoke(initial, {"recursion_limit": MAX_CALLS * 3 + 4})
