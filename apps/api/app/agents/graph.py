import json

from langgraph.graph import END, START, StateGraph

from app.agents.prompts import ANSWER, CHOOSE_TOOL, ROLES, SUPERVISOR
from app.agents.state import AgentState
from app.agents.tools import TOOLS


def pick(reply: str, options, default: str) -> str:
    """Accept only a known name. Anything else the model says becomes the default."""
    return next((name for name in options if name.lower() in reply.lower()), default)


def supervisor(state: AgentState) -> AgentState:
    return {"role": pick(state["model"].ask(SUPERVISOR, state["question"]), ROLES, "CFO")}


def choose_tool(state: AgentState) -> AgentState:
    return {"tool": pick(state["model"].ask(CHOOSE_TOOL, state["question"]), TOOLS, "business_summary")}


def answer(state: AgentState) -> AgentState:
    data = TOOLS[state["tool"]](state["db"], state["organization_id"])
    message = f"QUESTION:\n{state['question']}\n\nDATA ({state['tool']}):\n{json.dumps(data)}"
    return {"answer": state["model"].ask(f"{ROLES[state['role']]}\n{ANSWER}", message)}


_graph = StateGraph(AgentState)
_graph.add_node("supervisor", supervisor)
_graph.add_node("choose_tool", choose_tool)
_graph.add_node("write_answer", answer)
_graph.add_edge(START, "supervisor")
_graph.add_edge("supervisor", "choose_tool")
_graph.add_edge("choose_tool", "write_answer")
_graph.add_edge("write_answer", END)
assistant = _graph.compile()
