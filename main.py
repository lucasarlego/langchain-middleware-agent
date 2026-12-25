"""Admin assistant: chat with it in the terminal."""

import asyncio

from agent import build_agent


async def main() -> None:
    agent, state = build_agent(), {"messages": []}
    while text := input("\nyou > ").strip():  # an empty line exits
        messages = [*state["messages"], {"role": "user", "content": text}]
        state = await agent.ainvoke({**state, "messages": messages})
        print("agent >", state["messages"][-1].text)


if __name__ == "__main__":
    asyncio.run(main())
