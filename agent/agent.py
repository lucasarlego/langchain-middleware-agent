"""Composition only: puts model, state, tools and middleware together."""

from langchain.agents import create_agent

from .config import MODEL
from .middleware import (
    Audit,
    admin_only,
    block_password,
    hide_cpf,
    hide_email,
    limit_model_calls,
    prompt_by_role,
    retry_on_failure,
)
from .state import State
from .tools import check_service, delete_user, get_user, identify


def build_agent(model=MODEL):
    return create_agent(
        model,
        tools=[identify, get_user, delete_user, check_service],
        state_schema=State,
        # Order matters: among the ones that wrap a call, the first in the list is the outermost.
        middleware=[
            block_password,
            hide_cpf,
            hide_email,
            limit_model_calls,
            prompt_by_role,
            Audit(),  # outside admin_only, to also record what was denied
            admin_only,
            retry_on_failure,
        ],
    )
