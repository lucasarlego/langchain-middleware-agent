"""Proves each middleware with a fake model: runs in seconds, with no key and no quota."""

import unittest

from agent import build_agent
from langchain.messages import AIMessage
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel


class FakeModel(GenericFakeChatModel):
    """Follows a script and keeps what it received on each call."""

    received: list = []

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, *args, **kwargs):
        self.received.append(messages)
        return super()._generate(messages, *args, **kwargs)


def use(tool: str, **arguments) -> AIMessage:
    return AIMessage("", tool_calls=[{"name": tool, "args": arguments, "id": f"{tool}-{arguments}"}])


async def chat(question: str, *script: AIMessage, **state):
    model = FakeModel(messages=iter([*script, AIMessage("done")]), received=[])
    final = await build_agent(model).ainvoke({"messages": [{"role": "user", "content": question}], **state})
    return final, model.received


def tool_results(state) -> list[str]:
    return [m.text for m in state["messages"] if m.type == "tool"]


class Prebuilt(unittest.IsolatedAsyncioTestCase):
    async def test_model_never_receives_personal_data(self):
        _, received = await chat("My CPF is 999.888.777-66", use("get_user", number="42"))
        read = " ".join(m.text for m in received[-1])
        for value in ("999.888.777-66", "222.333.444-55", "carla@orla.example"):
            self.assertNotIn(value, read)
        self.assertIn("Carla Nunes", read)

    async def test_stops_at_the_fifth_model_call(self):
        _, received = await chat("hi", *[use("get_user", number=str(n)) for n in range(9)])
        self.assertEqual(len(received), 5)

    async def test_retries_a_lookup_that_failed(self):
        state, _ = await chat("is payroll up?", use("check_service", name="payroll"))
        self.assertEqual(tool_results(state), ["payroll: up"])
        self.assertGreater(state["audit_log"][0]["ms"], 300)  # it waited before trying again


class Custom(unittest.IsolatedAsyncioTestCase):
    async def test_only_an_administrator_deletes(self):
        for role, deletes in ((None, False), ("analyst", False), ("administrator", True)):
            with self.subTest(role=role):
                initial = {"role": role} if role else {}
                state, _ = await chat("delete 42", use("delete_user", number="42"), **initial)
                self.assertEqual(state.get("deleted", []), ["42"] if deletes else [])
                self.assertEqual(tool_results(state)[0].startswith("Denied"), not deletes)

    async def test_prompt_follows_the_role(self):
        _, received = await chat("I am ADM-77", use("identify", code="ADM-77"))
        before, after = (messages[0].text for messages in received)
        self.assertIn("has not identified", before)
        self.assertIn("is an administrator", after)

    async def test_password_never_reaches_the_model_or_the_history(self):
        for message, reply in (("minha senha é abacate123", "Não envie"), ("my password is abacate123", "Do not")):
            with self.subTest(message=message):
                state, received = await chat(message)
                self.assertEqual(received, [])
                self.assertNotIn("abacate123", str(state))
                self.assertTrue(state["messages"][-1].text.startswith(reply))

    async def test_audit_records_even_what_was_denied(self):
        state, _ = await chat("delete 42", use("delete_user", number="42"), use("get_user", number="42"))
        self.assertEqual([r["outcome"] for r in state["audit_log"]], ["failed or denied", "done"])


if __name__ == "__main__":
    unittest.main()
