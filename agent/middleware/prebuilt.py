"""Middleware that ships with LangChain: there is only configuration here."""

from langchain.agents.middleware import ModelCallLimitMiddleware, PIIMiddleware, ToolRetryMiddleware

# Replace the data before the model reads it, both in the person's message and in the tool results.
hide_email = PIIMiddleware("email", strategy="redact", apply_to_tool_results=True)
hide_cpf = PIIMiddleware(
    "cpf",  # not a built-in type: it only needs a way to be recognized
    detector=r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
    strategy="mask",
    apply_to_tool_results=True,
)

# Counts per question (run), not over the whole conversation (thread).
limit_model_calls = ModelCallLimitMiddleware(run_limit=5)

# Only for the lookup: repeating a tool that writes could write twice.
retry_on_failure = ToolRetryMiddleware(
    tools=["check_service"], retry_on=(ConnectionError,), max_retries=2, initial_delay=0.5
)
