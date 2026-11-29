# .agents

Ferramentas para agentes de código (Claude Code, Codex etc.), versionadas no repositório.

- `.claude/skills` → symlink para `.agents/skills`
- `.mcp.json` (raiz) → symlink para `.agents/mcp.json`

## Skills oficiais copiadas

| Skill | Origem | Versão do pacote |
|---|---|---|
| `skills/developing-with-streamlit` | `streamlit/.agents/skills/` (bundled no pacote) | streamlit 1.67.0 |
| `skills/fastapi` | `fastapi/.agents/skills/` (bundled no pacote) | fastapi 0.165.0 |

Os instaladores oficiais (`streamlit skills`, `library-skills install --skill fastapi`) criam symlinks para o `site-packages` do ambiente virtual, que não podem ser versionados. Por isso as pastas foram copiadas (sem `__pycache__`).

**Atualizar** após trocar a versão do pacote no `requirements.txt` (com o venv do projeto ativo):

```bash
SP=$(python -c "import sysconfig; print(sysconfig.get_paths()['purelib'])")
rm -rf .agents/skills/developing-with-streamlit .agents/skills/fastapi
cp -rL "$SP/streamlit/.agents/skills/developing-with-streamlit" .agents/skills/
cp -rL "$SP/fastapi/.agents/skills/fastapi" .agents/skills/
find .agents/skills -name __pycache__ -type d -prune -exec rm -rf {} +
```

Em seguida, atualize as versões na tabela acima.

## MCP: Streamlit Agent API

`mcp.json` registra o servidor MCP oficial do Streamlit (experimental) em `http://localhost:8501/_stcore/agent/mcp`, transporte HTTP. Ferramentas expostas: `interact` e `get_data`.

O servidor só existe com o app rodando e a API habilitada, que é **desligada por padrão**:

```bash
streamlit run ui/app.py --server.enableAgentApi=true
```

Use apenas em desenvolvimento local. Qualquer pessoa que alcance a porta consegue usar a API, e cada requisição executa o app, inclusive callbacks e efeitos colaterais. Não habilite `enableAgentApi` no `.streamlit/config.toml`.
