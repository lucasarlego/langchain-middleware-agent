from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime
from langgraph.types import Command

from ..data import ACCESS_CODES


def identify(code: str, runtime: ToolRuntime) -> Command | str:
    """Identifies the person by their access code, such as ANA-10, and sets what they may do."""
    role = ACCESS_CODES.get(code.strip().upper())
    if not role:
        return "Invalid access code."
    message = ToolMessage(f"Identified as {role}.", tool_call_id=runtime.tool_call_id)
    return Command(update={"role": role, "messages": [message]})
