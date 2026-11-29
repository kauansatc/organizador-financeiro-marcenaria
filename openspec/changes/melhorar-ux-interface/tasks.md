# Tasks

## 1. Atrasos de todos os meses (API)

- [x] 1.1 `DebitoRepo.listar_atrasados(hoje, cliente_id=None)` (PENDENTE com previsão < hoje, ordenado pela previsão) e `ServicoClientesDebitos.listar_atrasados`. Verificar com testes de integração: entra um atraso de outubro; ficam de fora um recebido vencido e um pendente com previsão hoje; o filtro por cliente funciona.
- [x] 1.2 Rota `GET /debitos/atrasados` (somente FINANCEIRO), declarada antes de `/debitos/{id}`, e `ClienteAPI.listar_atrasados`. Verificar com testes de sistema: 200 com `hoje` fixo em 28/11/2026, 403 para CEO, 401 sem token. Os CT-02, CT-03 e CT-05 continuam passando.

## 2. Sessão persistente (U1, U2)

- [x] 2.1 Criar `ui/servidor.py` com `st.App("app.py")`:
  - rotas `GET/POST /entrar` (página HTML pt-BR com as cores do tema) e `GET /sair`;
  - middleware que exige o cookie `organizador_sessao` em `GET /`;
  - variável `ORGANIZADOR_COOKIE_SEGURO`.

  Verificar com `tests/ui/test_servidor.py` (starlette TestClient + API falsa):
  - `/` sem cookie dá 303 para `/entrar`;
  - um login válido grava o cookie HttpOnly e SameSite=Lax e redireciona para `/`;
  - um login inválido devolve 200 com "Login ou senha inválidos." e o login digitado preservado;
  - `/sair` apaga o cookie e chama o logout.
- [x] 2.2 Ajustar `ui/app.py`:
  - ler o token do `session_state` ou do cookie e validar com `/auth/me` uma vez por sessão;
  - remover o formulário de login;
  - "Sair" vira `st.link_button` para `/sair`.

  Ajustar também `componentes.chamar`: um 401 mostra "Sessão expirada" com "Entrar novamente" (`/sair`) e interrompe a página.

  Verificar com `AppTest`: com token válido no `session_state`, o menu aparece conforme o perfil; com `/auth/me` dando 401, aparecem o aviso e o link.
- [x] 2.3 Atualizar os alvos `ui` e `run` do `Makefile` para `streamlit run ui/servidor.py` e documentar no README:
  - o fluxo de login;
  - o cookie;
  - `ORGANIZADOR_COOKIE_SEGURO`;
  - a linha nova na tabela de divergências.

  Verificar com `make run` e o agent-browser:
  - entrar, recarregar e continuar autenticado;
  - abrir em outra aba e continuar autenticado;
  - `document.cookie` sem o token;
  - sair, recarregar e cair em `/entrar`.

## 3. Linhas, menus e diálogos (U4, U5, U6)

- [x] 3.1 Em `ui/componentes.py`, criar:
  - `linha_registro` (bloco de informações à esquerda, ação principal opcional, `st.menu_button` "Mais ações" com Editar e Excluir);
  - o mecanismo de pedido de edição por `session_state`;
  - `faltando(dados, rotulos)`.

  Adaptar `confirmar_exclusao` para aceitar um texto de aviso opcional.

  Verificar com teste unitário de `faltando` e com `AppTest` de uma página mínima que use `linha_registro`.
- [x] 3.2 Página de lançamentos:
  - usar `linha_registro`, com legenda sem o mês;
  - diálogo "Editar lançamento";
  - validação de obrigatórios com `faltando`.

  Verificar com testes `AppTest`:
  - salvar sem categoria e sem valor mostra "Preencha: Categoria, Valor (R$)." e não chama a API;
  - fechar o diálogo de edição não chama `editar_lancamento`.

  Atualizar `test_def03_cancelar_exclusao_lancamento.py` para disparar pelo menu, e ele deve continuar passando.
- [x] 3.3 Página de clientes e débitos:
  - `linha_registro` para débitos (ação principal Marcar recebido/pendente) e para clientes;
  - diálogos de edição;
  - validação de obrigatórios;
  - o diálogo de exclusão de cliente traz o aviso da regra.

  Verificar com `AppTest`: o texto do aviso aparece no diálogo do cliente. Atualizar `test_def03_cancelar_exclusao_debito.py`, que deve continuar passando.

## 4. Atrasos, filtros e resumo na interface (U3, U7, U8, U9)

- [x] 4.1 Na página de débitos:
  - aviso geral de atraso, vindo de `listar_atrasados` e independente do mês;
  - opção "Atrasado" no filtro de situação, que usa o endpoint e desabilita o seletor de mês.

  Verificar com `AppTest`, usando uma API falsa que tem um atraso em outubro e a tela em dezembro: o aviso mostra 1 débito e o valor dele; com "Atrasado" selecionado, a lista traz o débito de outubro.
- [x] 4.2 Alinhar os filtros das duas páginas (`st.pills` ou o plano B do U8). Retoques:
  - `anchor=False` nos títulos;
  - na sidebar, o perfil sem repetir o nome.

  Verificar com uma captura do agent-browser a 1366×900: os rótulos dos filtros ficam na mesma altura.
- [x] 4.3 No resumo:
  - variação contra o mês anterior em `st.metric` (delta);
  - selo "Lucro positivo" ou "Risco de caixa".

  Verificar com testes `AppTest` em `tests/ui/test_resumo_ui.py`:
  - delta +R$ 729,55 com o anterior em R$ 1.000,00;
  - selo verde com lucro positivo;
  - selo vermelho com lucro negativo;
  - sem selo com lucro zero.

## 5. Verificação integrada e documentação

- [x] 5.1 Documentar em `.agents/README.md`:
  - a instalação do agent-browser (`npm i -g agent-browser && agent-browser install`);
  - o `--args "--no-sandbox"` no Linux;
  - o clique via `eval` em widgets do Streamlit;
  - o roteiro de verificação do U10.

  Verificar executando o roteiro como está escrito.
- [x] 5.2 Rodar `make test` com tudo verde. Repetir o roteiro do agent-browser a 1366×900 e a 390×844, como Financeiro e como CEO, e confirmar:
  - nenhuma linha quebra a 1366px;
  - o F5 mantém a sessão;
  - o atraso de mês anterior aparece.

  Registrar o resultado em `evidencias/testes-etapa6.md`.

## Workflow follow-up

- Arquivar `implementar-organizador-financeiro` antes de arquivar esta change, para que os deltas ADDED de `clientes-debitos` e `consolidacao-mensal` tenham as specs principais de destino.
