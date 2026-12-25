"""Custom, with @before_agent: ends the run before spending a model call."""

import re

from langchain.agents.middleware import before_agent
from langchain.messages import AIMessage, HumanMessage

PASSWORD = re.compile(r"\b(senha|password)\s*(?:é|is|:|=)\s*\S+", re.IGNORECASE)

# The model does not take part in this answer, so the word that was used tells the language.
REPLIES = {
    "senha": "Não envie senhas por aqui. Apaguei sua mensagem desta conversa; troque a senha por segurança.",
    "password": "Do not send passwords here. I removed your message from this conversation; change it to be safe.",
}


@before_agent(can_jump_to=["end"])  # without declaring the destination, jump_to is ignored
def block_password(state, runtime):
    last = state["messages"][-1]
    if not (found := PASSWORD.search(last.text)):
        return None
    return {
        "messages": [
            HumanMessage("[message removed: it contained a password]", id=last.id),  # same id: replaces it
            AIMessage(REPLIES[found[1].lower()]),
        ],
        "jump_to": "end",
    }
