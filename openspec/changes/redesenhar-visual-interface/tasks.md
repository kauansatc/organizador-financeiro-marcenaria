# Tasks

## 1. Fontes e paleta (V3, V4)

- [x] 1.1 Spike: baixar IBM Plex Sans 400/600 (`woff2`) e `OFL.txt` para `ui/static/fontes/`, montar `/fontes` em `sessao_web.ROTAS` e declarar `[[theme.fontFaces]]` com `url = "/fontes/..."`. Verificar com o agent-browser, com `make ui`, que `document.fonts.check('16px "IBM Plex Sans"')` é `true` no resumo e que a aba de rede não mostra requisições de fonte para outros domínios. Se falhar, aplicar o plano B da V3 (`enableStaticServing`) e registrar o resultado na V3 do design.md.
- [x] 1.2 Trocar o `[theme]` de `.streamlit/config.toml` para a paleta da V4 (`baseRadius = "0.25rem"`, `font`/`headingFont` e `headingFontWeights = 600`) e conferir com uma captura de tela do agent-browser a 1366×900.
- [x] 1.3 Em `ui/sessao_web.py`, criar o dicionário `CORES`, usá-lo no CSS de `/entrar` junto do `@font-face` local, e adicionar em `tests/ui/test_servidor.py`:
  - um teste que confere `CORES` contra `config.toml` (via `tomllib`);
  - um teste de contraste WCAG ≥ 4,5:1 para os pares da tabela da V4;
  - um teste de que `GET /fontes/IBMPlexSans-Regular.woff2` responde 200 sem cookie.
  Verificar com `make test`.

## 2. Tabela de registros (V1, V2)

- [x] 2.1 Criar `componentes.tabela_registros`, com a barra de ações antes da tabela, botões desabilitados sem seleção, Excluir chamando `pedir_exclusao` e Editar devolvendo o registro. Criar também o `Styler` da coluna Situação e o `Styler.format` da coluna Valor, numérica. Spike: no navegador, clicar no cabeçalho Valor e conferir que R$ 820,45 fica antes de R$ 2.500,00; se não ficar, aplicar o plano B da V2 e registrar no design.md. Remover `linha_registro` e `badge_situacao`, se não forem mais usados. Reescrever `tests/ui/test_componentes.py` para:
  - botões desabilitados sem seleção;
  - a coluna Valor do DataFrame é numérica e exibida como "R$ 2.500,00";
  - seleção via `session_state` mais Editar devolve o registro;
  - Excluir abre o diálogo com o aviso, e Cancelar não exclui.
  Verificar com `make test`.
- [x] 2.2 Trocar a lista de `ui/paginas/lancamentos.py` pela tabela (colunas Descrição, Categoria, Valor), com o total na barra e o `placeholder` para lista vazia. Atualizar `tests/ui/test_def03_cancelar_exclusao_lancamento.py` para selecionar a linha via `session_state` e clicar em Excluir ou Editar na barra. Verificar que os 6 testes desse arquivo passam.
- [x] 2.3 Trocar as listas de `ui/paginas/clientes_debitos.py`:
  - débitos: colunas Descrição, Cliente, Previsão, Valor e Situação, com Marcar recebido ou Marcar pendente como ação extra;
  - clientes: coluna Nome, com o aviso de exclusão mantido.
  Atualizar `tests/ui/test_def03_cancelar_exclusao_debito.py`, incluindo um teste de que um débito pendente selecionado oferece Marcar recebido e não oferece Marcar pendente. Verificar com `make test`.

## 3. Menos enfeite e resumo (V5)

- [x] 3.1 Aplicar as regras de ícones e legendas da V5 em `ui/app.py`, `ui/componentes.py` (incluindo `pedir_novo_login` e os selos sem ícone) e nas três páginas. Verificar com `grep -rn 'icon=' ui/` que restam só a navegação, o "Sair" e os botões da barra de ações.
- [x] 3.2 Reorganizar `ui/paginas/resumo.py` em três `st.metric` (lucro, recebimentos previstos, total de despesas) mais um `st.table` de detalhamento. Atualizar `tests/ui/test_resumo_ui.py` para conferir:
  - a ordem dos três indicadores;
  - os seis itens do detalhamento com os valores da API falsa;
  - o selo e o delta, que continuam.
  Verificar com `make test`.

## 4. Documentação e verificação final

- [x] 4.1 Atualizar:
  - o README: a linha de arquitetura que cita `ui/sessao_web.py` passa a citar também as fontes, e entra uma linha nas divergências se a Etapa 5 previa listas em outro formato;
  - o roteiro do agent-browser em `.agents/README.md`: seleção na tabela por clique de mouse em coordenadas, não por `el.click()`.
  Verificar que os comandos do roteiro rodam como escritos.
- [x] 4.2 Verificação de ponta a ponta com o agent-browser em 1366×900 e 390×844, como Financeiro e como CEO:
  - fonte carregada;
  - seleção de um débito, Marcar recebido e exclusão com Cancelar;
  - tabela rolando a 390px;
  - resumo com três indicadores.
  Rodar `make test` com tudo verde e regenerar `evidencias/testes-etapa6.md`.

## 5. Atalhos (V6) e diálogo ao clicar na linha (revertido)

- [x] 5.1 ~~Trocar a barra de ações pelo diálogo aberto ao clicar na linha~~ — implementado no commit `04cbd75` e revertido na 5.5.
- [x] 5.2 Botão "Mês atual" em Lançamentos, Débitos e Resumo, com testes de: desabilitado no mês corrente; clique volta ao mês corrente; em Débitos, o clique também retira o filtro Atrasado. Verificar com `make test`.
- [x] 5.3 "Ver atrasados":
  - em Débitos, aplica o filtro Atrasado e some com ele aplicado; sai a frase "Escolha a situação Atrasado para vê-los.";
  - no Resumo, spike do `st.switch_page` com o filtro gravado no `session_state` (plano B da V6 se o filtro não chegar); botão só para o Financeiro.
  Testes para os dois casos e para o CEO sem o botão. Verificar com `make test`.
- [x] 5.4 Atualizar o roteiro de `.agents/README.md` (clicar na linha e esperar o diálogo), verificar com o agent-browser a 1366×900 e 390×844, como Financeiro e como CEO, rodar `make test` e regenerar `evidencias/testes-etapa6.md`.

- [x] 5.5 Voltar à barra de ações da tarefa 2.1, mantendo os atalhos da 5.2 e da 5.3: restaurar `tabela_registros`, as páginas e os testes da barra, e o roteiro do agent-browser. Verificar com `make test`.

- [x] 5.6 Seleção múltipla na tabela (`multi-row`): Editar só com uma linha; Excluir em lote com uma confirmação que nomeia os registros e mensagem das recusas parciais; Marcar recebido/pendente em lote só com situações iguais. Testes em `test_componentes.py` e nos dois DEF-03: Editar desabilitado com duas linhas; Cancelar em lote não exclui; Confirmar exclui todos; recusa parcial informada; mistura pendente/recebido desabilita Marcar recebido; dois pendentes recebidos de uma vez. Verificar com `make test`.
- [x] 5.7 Verificar a seleção múltipla com o agent-browser a 1366×900 e 390×844, atualizar o roteiro de `.agents/README.md` e regenerar `evidencias/testes-etapa6.md`.

## Workflow follow-up

- Arquivar `implementar-organizador-financeiro`, depois `melhorar-ux-interface` e por fim esta change.
