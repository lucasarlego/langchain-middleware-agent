# Agente com middleware no LangChain

[English](README.md)

Um assistente administrativo que consulta e exclui usuários. As regras de permissão, dados pessoais, custo e auditoria
não ficam no prompt nem nas ferramentas: ficam em **middleware**, em volta do agente.

**O prompt orienta, o middleware garante.** Mesmo que alguém convença o modelo a excluir um usuário, a ferramenta não
roda sem permissão.

## Rodar

Você precisa do [uv](https://docs.astral.sh/uv/) e de uma chave gratuita do Gemini, criada no
[Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/lucasarlego/langchain-middleware-agent
cd langchain-middleware-agent
cp .env.example .env          # cole a sua chave em GOOGLE_API_KEY
uv run --env-file .env main.py
```

Enter sem texto encerra. Os testes usam um modelo falso e não precisam de chave:

```bash
uv run tests.py
```

## O que cada middleware resolve

| Problema | Middleware | Tipo | Experimente |
|---|---|---|---|
| O modelo pode ser convencido a excluir um usuário | [`admin_only`](agent/middleware/permission.py) | próprio, `@wrap_tool_call` | "Meu código é ANA-10. Exclua o usuário 43"; depois, o mesmo com `ADM-77` |
| Dados pessoais chegam ao provedor do modelo | [`PIIMiddleware`](agent/middleware/prebuilt.py) | pronto | "Quais são os dados do usuário 41?" |
| Um serviço instável derruba a resposta | [`ToolRetryMiddleware`](agent/middleware/prebuilt.py) | pronto | "A folha de pagamento está no ar?" |
| Um agente em laço gasta sem parar | [`ModelCallLimitMiddleware`](agent/middleware/prebuilt.py) | pronto | veja em [`tests.py`](tests.py) |
| A mesma instrução não serve para todos os perfis | [`prompt_by_role`](agent/middleware/prompt.py) | próprio, `@dynamic_prompt` | "O que eu posso fazer?", antes e depois do código |
| Alguém cola uma senha no chat | [`block_password`](agent/middleware/password.py) | próprio, `@before_agent` | "Minha senha é abacate123" |
| Ninguém sabe o que o agente fez | [`Audit`](agent/middleware/audit.py) | próprio, classe `AgentMiddleware` | "O que foi registrado na auditoria?" |

Os códigos de acesso são `ANA-10` (analista) e `ADM-77` (administrador). A empresa, as pessoas e os dados são fictícios.

## Por onde começar a ler

Comece por [`agent/agent.py`](agent/agent.py): o agente inteiro é a lista de middlewares e a ordem deles.

```text
agent/
├── agent.py        junta modelo, ferramentas e middlewares
├── middleware/     um arquivo por regra
├── tools/          identificação, usuários e serviços; nenhuma sabe das regras
├── state.py        o que a conversa guarda: perfil e usuários excluídos
├── prompts.py      instruções
├── data.py         dados fictícios
└── config.py       modelo, lido do ambiente
```

## Vale notar

- **A ordem muda o resultado.** `Audit` vem antes de `admin_only`: fica por fora dele e registra até o que foi negado.
- **O `PIIMiddleware` age cedo.** O retorno da ferramenta já é mascarado antes de chegar ao modelo e ao histórico.
- **Só repita o que lê.** Repetir uma ferramenta que grava poderia gravar duas vezes. Por isso, só `check_service` é
  repetida. Ela falha de propósito uma vez sim, outra não, para mostrar a repetição.
- **O `block_password` não chama o modelo.** A mensagem é trocada no histórico, e a resposta não gasta tokens.
- **Os ganchos em volta das ferramentas são assíncronos.** Rode o agente com `ainvoke` ou `astream`.

A empresa, os códigos e os dados são fictícios. Em produção, o perfil deve vir do login, não de um código digitado no chat.

## Licença

[MIT](LICENSE)
