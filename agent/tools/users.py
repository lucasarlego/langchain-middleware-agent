from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime
from langgraph.types import Command

from ..data import USERS


def _exists(number: str, runtime: ToolRuntime) -> bool:
    return number in USERS and number not in runtime.state.get("deleted", [])


def get_user(number: str, runtime: ToolRuntime) -> dict | str:
    """Looks up the name, department, email and CPF (Brazilian tax ID) of a user by number."""
    return USERS[number] if _exists(number, runtime) else f"User {number} not found."


def delete_user(number: str, runtime: ToolRuntime) -> Command | str:
    """Deletes a user by number. The action is permanent."""
    # No permission check here: the admin_only middleware takes care of that.
    if not _exists(number, runtime):
        return f"User {number} not found."
    message = ToolMessage(f"User {number} deleted.", tool_call_id=runtime.tool_call_id)
    return Command(update={"deleted": [number], "messages": [message]})
