from typing import Annotated
from typing_extensions import TypedDict

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from prompts import SYSTEM_PROMPT
from tools import get_file_tree, list_files, read_file, search_code

TOOLS = [get_file_tree, list_files, read_file, search_code]


class State(TypedDict):
    messages: Annotated[list, add_messages]
    repo_path: str


def build_agent(model: str = "claude-sonnet-4-6"):
    llm = ChatAnthropic(model=model, temperature=0).bind_tools(TOOLS)
    tool_node = ToolNode(TOOLS)

    def call_model(state: State):
        system = SystemMessage(content=SYSTEM_PROMPT.format(repo_path=state["repo_path"]))
        response = llm.invoke([system] + state["messages"])
        return {"messages": [response]}

    def should_continue(state: State) -> str:
        last = state["messages"][-1]
        return "tools" if getattr(last, "tool_calls", None) else END

    graph = StateGraph(State)
    graph.add_node("agent", call_model)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue)
    graph.add_edge("tools", "agent")

    return graph.compile()
