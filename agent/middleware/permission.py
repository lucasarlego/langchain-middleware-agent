"""Custom, with @wrap_tool_call: decides whether the tool gets to run."""

from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage

RESTRICTED = {"delete_user"}


@wrap_tool_call
async def admin_only(request, handler):
    call = request.tool_call
    if call["name"] in RESTRICTED and request.state.get("role") != "administrator":
        # Without calling handler, the tool does not run. The model gets this text instead of the result.
        return ToolMessage(
            "Denied: only administrators may perform this action.",
            name=call["name"],
            tool_call_id=call["id"],
            status="error",
        )
    return await handler(request)
