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
.venv/bin/streamlit run ui/servidor.py --server.enableAgentApi=true
```

O login agora é por cookie (página `/entrar`). Uma sessão aberta pela Agent API não tem esse cookie e por isso cai em "Sessão expirada". Para conferir telas autenticadas, use o agent-browser (próxima seção).

Use apenas em desenvolvimento local. Qualquer pessoa que alcance a porta consegue usar a API, e cada requisição executa o app, inclusive callbacks e efeitos colaterais. Não habilite `enableAgentApi` no `.streamlit/config.toml`.

## agent-browser: conferir a interface no navegador

[agent-browser](https://github.com/vercel-labs/agent-browser) é uma CLI que controla um Chrome headless para agentes. Instalação (uma vez, fora do repositório):

```bash
npm i -g agent-browser && agent-browser install
agent-browser skills get core      # guia de uso, na versão instalada
```

Dois cuidados encontrados neste projeto:

- **Linux com AppArmor (Ubuntu 23.10+):** o Chrome não sobe ("No usable sandbox!"). Passe `--args "--no-sandbox"`, só para uso local.
- **Widgets do Streamlit:** o clique do CDP (`agent-browser click @e3`) não dispara botões de linha, `segmented_control` nem menus. Clique pelo DOM: `agent-browser eval 'el.click()'`.

### Roteiro (design U10 da change `melhorar-ux-interface`)

Com `make seed-demo` e `make run` no ar:

```bash
AB="agent-browser --session organizador --args --no-sandbox"
clicar() {  # clica no botão/link visível cujo texto termina com $1
  $AB eval "[...document.querySelectorAll('button,a,[role=option]')].filter(e=>e.innerText.trim().endsWith('$1')&&e.offsetParent)[0].click()"
  sleep 1.5
}
entrar() {  # entrar <login> <senha>
  $AB open http://localhost:8501/sair
  $AB eval "login.value='$1';senha.value='$2';document.forms[0].submit()"
  $AB wait --text "Resumo mensal"; sleep 1.5
}

for tela in "1366 900" "390 844"; do
  $AB set viewport $tela
  entrar financeiro financeiro123
  $AB screenshot "lancamentos-${tela% *}.png"
  clicar "Clientes e débitos"; $AB screenshot "debitos-${tela% *}.png"
  clicar "Resumo mensal";      $AB screenshot "resumo-${tela% *}.png"
  entrar ceo ceo123;           $AB screenshot "ceo-${tela% *}.png"
done

# sessão: F5 mantém o login; o token não fica visível a JavaScript
$AB reload; $AB wait --text "Resumo mensal"
$AB eval 'document.cookie.includes("organizador_sessao")'   # deve imprimir false
$AB close
```

Confira nas capturas:
- nenhuma linha de registro quebra a 1366px;
- os rótulos dos filtros ficam na mesma altura;
- o aviso de atraso soma os débitos de todos os meses.
