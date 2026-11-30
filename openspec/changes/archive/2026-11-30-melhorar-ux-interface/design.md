# Design

## Context

- **Origem.** A revisão foi feita com o agent-browser 0.45 sobre `make seed-demo` (veja proposal.md, Why). As capturas de tela ficaram no scratchpad da sessão e não foram versionadas.
- **Base.** O código de partida é o da change `implementar-organizador-financeiro`: decisões D7 (token opaco na tabela `sessao`, 8 h), D9 (confirmação de exclusão na apresentação) e D16 (convenções de UI).
- **Restrições:**
  - Cada membro precisa explicar e alterar o código ao vivo na Etapa 8, então as soluções devem caber em poucos arquivos e usar só recursos nativos.
  - Nenhuma dependência nova.
  - A API continua sendo a única fonte de verdade da autenticação.
- **O que o Streamlit permite e o que não permite:**
  - O script do Streamlit roda sobre um WebSocket e não grava cookies.
  - `st.context.cookies` lê os cookies enviados na abertura da sessão, inclusive os HttpOnly.
  - Na versão 1.67, `st.App(script, routes=..., middleware=...)` acrescenta rotas Starlette ao mesmo servidor e funciona com `streamlit run`.
  - **Spike feito antes do design:** um middleware redirecionou `/` para a rota de login, a rota gravou um cookie HttpOnly e o script leu o valor por `st.context.cookies`. O `document.cookie` não mostrou o cookie.

## Goals / Non-Goals

**Goals:**
- Login que sobrevive ao F5 e a uma nova aba, sem token visível a JavaScript nem na URL.
- Uma só forma de linha de registro, reaproveitada pelas três listas.
- Atrasos de qualquer mês visíveis sem trocar o filtro de mês.

**Non-Goals:**
- "Lembrar de mim" ou renovação automática da sessão: a validade continua em 8 h, conforme D7.
- HTTPS ou cookie `Secure`, que fica para quando houver deploy (veja Risks).
- Traduzir os textos internos do Streamlit, como "Press Enter to submit form" e "Show password".
- Nomes acessíveis distintos para os botões de cada linha. O `st.menu_button` não aceita `aria-label` próprio; isso fica registrado como limitação.
- Paginação das listas.

## Decisions

### U1. Sessão por cookie HttpOnly gravado por rotas do servidor da UI

`ui/servidor.py` define `app = st.App("app.py", routes=[...], middleware=[...])`, e passa a ser o alvo de `streamlit run`.

- **`GET /entrar`:** devolve uma página HTML simples de login, com as cores do tema, `lang="pt-BR"`, rótulos `<label>` e foco no primeiro campo.
- **`POST /entrar`:**
  - chama `POST /auth/login` da API via `httpx`;
  - se der certo, grava o cookie `organizador_sessao` com o token (`HttpOnly`, `SameSite=Lax`, `Path=/`, `Max-Age` de 8 h) e responde `303` para `/`;
  - se falhar, mostra de novo o formulário com a mensagem da API e o login digitado.
- **`GET /sair`:** chama `POST /auth/logout` com o token do cookie, ignora erro, apaga o cookie e responde `303` para `/entrar`.
- **Middleware:** um `GET /` sem o cookie é redirecionado para `/entrar`. Os demais caminhos passam direto: estáticos, `_stcore`, WebSocket e as próprias rotas.
- **`ui/app.py`:**
  - lê `st.session_state.get("token") or st.context.cookies.get("organizador_sessao")`;
  - valida o token uma vez por sessão com `GET /auth/me` e guarda o usuário em `session_state`;
  - sem token válido, mostra "Sessão expirada" e um `st.link_button("Entrar novamente", "/sair")`;
  - o formulário de login do Streamlit sai daqui.
- **Testes:** os `AppTest` continuam funcionando, porque podem definir o `token` em `session_state`.
- **Sessão expirada no meio do uso:** `componentes.chamar`, ao receber 401, limpa o `session_state` e mostra o aviso com o link para `/sair`. A rota `/sair` apaga o cookie antigo antes de voltar ao login.

*Alternativas descartadas:*
- **Token em `st.query_params`:** expõe o token na URL e no histórico.
- **Componente JS gravando o cookie:** o cookie não seria HttpOnly, e o componente ficaria frágil.
- **`st.login` (OIDC):** exige um provedor externo e não usa os usuários da tabela `usuario`.
- **Manter o formulário do Streamlit e redirecionar depois:** não há como gravar o cookie sem passar o token por uma URL.

### U2. Logout por GET

`st.link_button` só faz GET. Um site de terceiros poderia forçar o logout (CSRF de logout), mas o impacto é baixo: o usuário só precisa entrar de novo.

O POST de login fica protegido por `SameSite=Lax` no cookie e por não haver estado prévio a sequestrar.

*Alternativa:* um formulário HTML com POST para o "Sair", que exigiria `st.html` com `<form>`. O Streamlit sanitiza esse HTML, então ficou descartado.

### U3. Atrasos: endpoint dedicado em vez de tornar o mês opcional

`GET /debitos/atrasados?cliente_id=` usa `SomenteFinanceiro` e `Hoje` e devolve a lista de `SaidaDebito`.

- **Serviço:** `ServicoClientesDebitos.listar_atrasados(cliente_id)`.
- **Repositório:** `DebitoRepo.listar_atrasados(hoje, cliente_id)` filtra `status = PENDENTE AND previsao_pagamento < hoje` e ordena por `previsao_pagamento`.
- **Regra:** usa a mesma função de domínio `esta_atrasado`; a consulta só pré-filtra no banco.
- **Por que um endpoint novo:** o contrato existente de `GET /debitos` (com `mes` obrigatório) continua igual, e os testes CT-02, CT-03 e CT-05 não mudam.
- **Na UI:**
  - o aviso geral chama esse endpoint;
  - o controle "Situação" ganha a opção "Atrasado";
  - com essa opção, a lista vem desse endpoint e o seletor de mês fica `disabled`.

### U4. Linha de registro como componente único

`componentes.linha_registro(titulo, detalhe, valor, *, situacao=None, acao_principal=None, ao_editar, ao_excluir, chave)` monta uma linha assim:

- um `st.container(border=True, horizontal=True, vertical_alignment="center")`;
- à esquerda, um bloco `width="stretch"` com o título em negrito e o detalhe em `st.caption` abaixo;
- em seguida, o valor e o badge;
- a ação principal opcional;
- por fim, o `st.menu_button("Mais ações", ["Editar", "Excluir"], icon=":material/more_vert:", key=...)`.

O retorno do menu define o que acontece:
- **"Excluir":** chama `pedir_exclusao` (o DEF-03 continua igual, só muda o gatilho).
- **"Editar":** grava o pedido de edição em `session_state`, e a página abre o diálogo de edição. O padrão é o mesmo do diálogo de exclusão, já validado com `st.rerun()`.

*Alternativas descartadas:*
- **`st.columns` com larguras fixas:** alinha melhor as colunas entre linhas, mas quebra em telas estreitas.
- **`st.dataframe` com seleção:** não comporta ações por linha.
- **Popover de edição (o modelo atual):** ocupa largura na linha, e o agent-browser mostrou cliques instáveis nele.

### U5. Diálogos de edição

Cada página define um `@st.dialog("Editar …")` que reaproveita `campos_do_lancamento` ou `campos_do_debito`. Salvar chama a API e depois `st.rerun()`. Fechar limpa o pedido de edição (`on_dismiss`).

### U6. Validação de obrigatórios no cliente

`componentes.faltando(dados, rotulos) -> list[str]` devolve os rótulos dos campos vazios. Se a lista não estiver vazia, a página mostra `st.error("Preencha: Categoria, Valor (R$).")` e não chama a API. As regras de negócio (valor ≥ 0, formato, limite) continuam só na API e no domínio, e a mensagem exibida é a dela.

### U7. Comparação do lucro

A página do resumo também busca `api.resumo(mes_anterior)` e passa `delta = lucro − lucro_anterior` para `st.metric`, com `delta_color="normal"`. O `st.metric` já mostra seta e sinal, então a informação não depende só da cor.

O selo usa `st.badge`: "Lucro positivo" em verde quando o lucro é maior que zero, "Risco de caixa" em vermelho quando é menor. Lucro zero fica sem selo.

O cálculo continua inteiro na API. A UI só subtrai dois valores que já vêm prontos, convertidos para `Decimal`.

*Alternativa:* um campo `lucro_mes_anterior` em `GET /resumo/{mes}`. Mudaria o contrato e o domínio por um ganho só de exibição.

### U8. Filtros alinhados

Os filtros usam `st.container(horizontal=True, vertical_alignment="bottom")`. Para que os rótulos fiquem na mesma altura, o controle de situação/categoria passa a usar `st.pills`, com a mesma altura de campo do `selectbox`.

Se ainda houver diferença, o plano B é `vertical_alignment="top"`, conferido por captura de tela.

**Na implementação:** medidos no navegador, o `st.pills` e o `st.segmented_control` deixavam o rótulo 8px abaixo dos `selectbox`. Por isso ficou o plano B (`vertical_alignment="top"`), com o controle de situação/categoria mantido como `segmented_control`.

### U9. Retoques

- `anchor=False` em `st.title` e `st.subheader`.
- A legenda dos lançamentos deixa de repetir o mês, que já está no filtro.
- Na sidebar, o perfil só aparece quando difere do nome.
- A página de login HTML já nasce centralizada.

### U10. Verificação com agent-browser

O roteiro manual fica em `.agents/README.md`.

**Problemas encontrados no spike e como contorná-los:**
- **Linux com AppArmor:** o Chrome só sobe com `--args "--no-sandbox"`.
- **Cliques do CDP em widgets do Streamlit:** o clique de mouse via CDP não disparou o `segmented_control`, os popovers nem os botões de linha. Clicar com `eval "el.click()"` funciona.

**O roteiro:**
- abrir em 1366×900 e em 390×844;
- entrar como Financeiro e como CEO;
- tirar uma captura de cada página.

O teste automatizado continua sendo o `AppTest` e o `TestClient`. O agent-browser é só para a evidência visual da Etapa 7.

## Risks / Trade-offs

- **`st.App` é um recurso recente do Streamlit, e a API pode mudar entre versões.**
  - O Streamlit está fixado no `requirements.txt`.
  - As rotas ficam isoladas em `ui/servidor.py`, com teste próprio via `starlette.testclient`.
- **O cookie não tem `Secure`, porque o uso é local em HTTP.**
  - Fica documentado. A variável `ORGANIZADOR_COOKIE_SEGURO=1` liga a flag quando houver HTTPS.
- **Duas telas de login fariam manutenção dobrada.**
  - O login do Streamlit é removido, e só a rota `/entrar` existe.
- **`st.context.cookies` só é lido na abertura da sessão do WebSocket.**
  - Toda entrada e saída passa por navegação completa (`303`), então o valor nunca fica desatualizado.
- **O `menu_button` esconde "Excluir" atrás de um clique a mais.**
  - Isso é intencional: reduz exclusão acidental, junto com o diálogo do DEF-03.
- **Os testes DEF-03 dependem das chaves dos botões.**
  - São atualizados na mesma tarefa que troca o gatilho.

## Migration Plan

1. Arquivar `implementar-organizador-financeiro`, para que as specs de `clientes-debitos` e `consolidacao-mensal` existam em `openspec/specs/`.
2. Fazer o deploy local: `make ui` passa a rodar `streamlit run ui/servidor.py`. O banco não muda.
3. Rollback: voltar o commit. Não há migração de dados.

## Open Questions

- Nenhuma que altere specs ou tarefas.
