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
- **Widgets do Streamlit:** o clique do CDP (`agent-browser click @e3`) não dispara botões, `segmented_control` nem menus. Clique pelo DOM: `agent-browser eval 'el.click()'`.
- **Tabelas (`st.dataframe`):** a grade é desenhada num canvas, então não há elemento por linha para `el.click()`, e o `agent-browser mouse` também não chegou à grade. Dispare `pointerdown`/`pointerup`/`click` em JS nas coordenadas da célula. Veja `linha` e `cabecalho` no roteiro: a linha `i` fica 35px abaixo do cabeçalho por linha, e a caixa de seleção fica na primeira coluna. A seleção é múltipla: cada `linha i` marca ou desmarca aquela linha. Com um diálogo aberto, clique nos botões dele por `[role=dialog] button`, porque a barra atrás tem um Excluir com o mesmo texto.

### Roteiro (design U10 de `melhorar-ux-interface`, atualizado em `redesenhar-visual-interface`)

Com `make seed-demo` e `make run` no ar:

```bash
AB="agent-browser --session organizador --args --no-sandbox"
clicar() {  # clica no botão/link visível cujo texto termina com $1
  $AB eval "[...document.querySelectorAll('button,a,[role=option]')].filter(e=>e.innerText.trim().endsWith('$1')&&e.offsetParent)[0].click()"
  sleep 1.5
}
grade() {  # grade <x relativo> <y relativo> [n-ésima tabela]: clique no canvas da tabela
  $AB eval "(()=>{const t=document.querySelectorAll('[data-testid=stDataFrame]')[${3:-0}];
    t.scrollIntoView({block:'center'}); const r=t.getBoundingClientRect();
    const x=r.left+$1, y=r.top+$2, el=document.elementFromPoint(x,y);
    const o={bubbles:true,clientX:x,clientY:y,button:0,buttons:1,pointerId:1,pointerType:'mouse',isPrimary:true};
    el.dispatchEvent(new PointerEvent('pointerdown',o)); o.buttons=0;
    el.dispatchEvent(new PointerEvent('pointerup',o)); el.dispatchEvent(new MouseEvent('click',o))})()"
  sleep 2
}
linha() { grade 16 $((35 + 35 * $1 + 17)) "$2"; }   # linha <i a partir de 0>: marca a seleção
cabecalho() { grade "$1" 17 "$2"; }                  # cabecalho <x da coluna>: ordena
entrar() {  # entrar <login> <senha>
  $AB open http://localhost:8501/sair
  $AB eval "login.value='$1';senha.value='$2';document.forms[0].submit()"
  $AB wait --text "Resumo mensal"; sleep 1.5
}

for tela in "1366 900" "390 844"; do
  $AB set viewport $tela
  entrar financeiro financeiro123
  $AB screenshot "lancamentos-${tela% *}.png"
  linha 0; $AB screenshot "lancamento-selecionado-${tela% *}.png"   # Editar e Excluir habilitados
  clicar "Clientes e débitos"; $AB screenshot "debitos-${tela% *}.png"
  linha 0; clicar "Excluir"; clicar "Cancelar"                       # DEF-03: nada é excluído
  linha 0; linha 1; $AB screenshot "debitos-dois-${tela% *}.png"     # Editar desabilitado; Excluir em lote
  clicar "Ver atrasados";      $AB screenshot "atrasados-${tela% *}.png" # filtro Atrasado, mês desabilitado
  clicar "Mês atual"                                                  # tira o filtro, volta ao mês corrente
  clicar "Resumo mensal";      $AB screenshot "resumo-${tela% *}.png"
  entrar ceo ceo123;           $AB screenshot "ceo-${tela% *}.png"
done

# sessão: F5 mantém o login; o token não fica visível a JavaScript
$AB reload; $AB wait --text "Resumo mensal"
$AB eval 'document.cookie.includes("organizador_sessao")'   # deve imprimir false
# fonte local carregada, sem requisição para outro domínio
$AB eval "document.fonts.check('16px \"IBM Plex Sans\"')"    # deve imprimir true
$AB eval "performance.getEntriesByType('resource').filter(r=>/woff/.test(r.name)).map(r=>r.name)"
$AB close
```

Confira nas capturas:
- as tabelas mostram valores em R$ alinhados à direita e rolam na horizontal a 390px;
- sem linha selecionada, Editar e Excluir ficam desabilitados; com duas, só Editar fica desabilitado;
- "Ver atrasados" aplica o filtro Atrasado, e "Mês atual" o retira;
- os rótulos dos filtros ficam na mesma altura;
- o aviso de atraso soma os débitos de todos os meses.
