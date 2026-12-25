"""What the conversation keeps besides the messages."""

import operator
from typing import Annotated, NotRequired

from langchain.agents import AgentState


class State(AgentState):
    role: NotRequired[str]  # missing until the person identifies themselves
    deleted: NotRequired[Annotated[list[str], operator.add]]  # only in this conversation; data.py never changes
