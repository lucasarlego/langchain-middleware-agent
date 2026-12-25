"""Custom, as a class: brings together a hook, a state field and a tool."""

import operator
import time
from typing import Annotated, NotRequired, TypedDict

from langchain.agents import AgentState
from langchain.agents.middleware import AgentMiddleware
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command


class Record(TypedDict):
    tool: str
    role: str
    outcome: str
    ms: int


class AuditState(AgentState):
    audit_log: NotRequired[Annotated[list[Record], operator.add]]


@tool
def get_audit_log(runtime: ToolRuntime) -> list[Record] | str:
    """Lists the tools used in this conversation, with role, outcome and duration in milliseconds."""
    return runtime.state.get("audit_log") or "No records yet."


class Audit(AgentMiddleware):
    state_schema = AuditState
    tools = [get_audit_log]

    async def awrap_tool_call(self, request, handler):
        start = time.perf_counter()
        response = await handler(request)
        ms = round((time.perf_counter() - start) * 1000)

        # The tool returns a message or a Command, which already carries other state changes.
        changes = response.update if isinstance(response, Command) else {"messages": [response]}
        record = Record(
            tool=request.tool_call["name"],
            role=request.state.get("role", "not identified"),
            outcome="failed or denied" if changes["messages"][-1].status == "error" else "done",
            ms=ms,
        )
        return Command(update={**changes, "audit_log": [record]})
