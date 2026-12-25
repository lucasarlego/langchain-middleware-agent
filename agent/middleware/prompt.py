"""Custom, with @dynamic_prompt: builds the instruction on every model call."""

from langchain.agents.middleware import ModelRequest, dynamic_prompt

from ..prompts import BY_ROLE, INSTRUCTION


@dynamic_prompt
def prompt_by_role(request: ModelRequest) -> str:
    return f"{INSTRUCTION}\n{BY_ROLE[request.state.get('role')]}"
