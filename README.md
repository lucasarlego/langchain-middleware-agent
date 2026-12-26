# LangChain middleware agent

[Português](README.pt-BR.md)

An admin assistant that looks up and deletes users. The rules about permission, personal data, cost and audit are not in
the prompt or in the tools: they live in **middleware**, around the agent.

**The prompt guides, the middleware guarantees.** Even if someone talks the model into deleting a user, the tool does
not run without permission.

## Run it

You need [uv](https://docs.astral.sh/uv/) and a free Gemini key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/lucasarlego/langchain-middleware-agent
cd langchain-middleware-agent
cp .env.example .env          # paste your key in GOOGLE_API_KEY
uv run --env-file .env main.py
```

An empty line exits. The tests use a fake model, so they need no key:

```bash
uv run tests.py
```

## What each middleware does

| Problem | Middleware | Kind | Try it |
|---|---|---|---|
| The model can be talked into deleting a user | [`admin_only`](agent/middleware/permission.py) | custom, `@wrap_tool_call` | "My code is ANA-10. Delete user 43", then the same with `ADM-77` |
| Personal data reaches the model provider | [`PIIMiddleware`](agent/middleware/prebuilt.py) | built-in | "What is the data of user 41?" |
| An unstable service breaks the answer | [`ToolRetryMiddleware`](agent/middleware/prebuilt.py) | built-in | "Is payroll up?" |
| An agent stuck in a loop keeps spending | [`ModelCallLimitMiddleware`](agent/middleware/prebuilt.py) | built-in | see [`tests.py`](tests.py) |
| One instruction does not fit every role | [`prompt_by_role`](agent/middleware/prompt.py) | custom, `@dynamic_prompt` | "What can I do?", before and after giving the code |
| Someone pastes a password in the chat | [`block_password`](agent/middleware/password.py) | custom, `@before_agent` | "My password is abacate123" |
| Nobody knows what the agent did | [`Audit`](agent/middleware/audit.py) | custom, `AgentMiddleware` class | "What was recorded in the audit log?" |

The access codes are `ANA-10` (analyst) and `ADM-77` (administrator). The company, the people and the data are fictional.

## Where to start reading

Start with [`agent/agent.py`](agent/agent.py): the whole agent is the list of middleware and its order.

```text
agent/
├── agent.py        puts model, tools and middleware together
├── middleware/     one file per rule
├── tools/          identification, users and services; none of them knows the rules
├── state.py        what the conversation keeps: role and deleted users
├── prompts.py      instructions
├── data.py         fictional data
└── config.py       model, read from the environment
```

## Worth noticing

- **Order changes the result.** `Audit` comes before `admin_only`, so it wraps it and also records what was denied.
- **`PIIMiddleware` acts early.** The tool result is already masked before it reaches the model and the history.
- **Retry only what reads.** Repeating a tool that writes could write twice, so only `check_service` is retried. It
  fails on purpose every other call, to show the retry.
- **`block_password` does not call the model.** The message is replaced in the history and the answer costs no tokens.
- **The hooks around tools are async.** Run the agent with `ainvoke` or `astream`.

The company, the codes and the data are fictional. In production, take the role from the login, not from a code typed in the
chat.

## License

[MIT](LICENSE)
