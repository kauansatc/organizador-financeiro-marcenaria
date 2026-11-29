# Tasks

## 1. Fundação do projeto (B03)

- [x] 1.1 Criar a estrutura de pastas do design D4 (`app/dominio`, `app/persistencia`, `app/aplicacao`, `app/api`, `ui/paginas`, `scripts`, `tests/{unit,integration,system,ui}`) com `__init__.py`, `.gitignore` (venv, `data/`, `__pycache__`) e verificar com `find app ui tests -type d`
- [x] 1.2 Criar `.python-version` (3.14) e `requirements.txt` com versões fixadas (fastapi, uvicorn, sqlalchemy 2.x, pydantic, bcrypt, httpx, streamlit, pytest) e `Makefile` com os alvos `install`, `seed`, `run`, `test` (D13); verificar que `make install` conclui sem erro e que `make test` roda (0 testes coletados)
- [x] 1.3 Implementar `app/persistencia/db.py` (engine SQLite em arquivo ou em memória, `PRAGMA foreign_keys=ON` em toda conexão, `criar_esquema()`) e o fixture pytest `db_session` com SQLite em memória; verificar com um teste de integração que confirma `foreign_keys = 1`
- [x] 1.4 Criar `.streamlit/config.toml` com o tema do D16, `ui/formatos.py` (moeda `R$ 1.229,55`, mês `nov/2026`, data `dd/mm/aaaa`, rótulos de categoria/situação) e `ui/componentes.py` (`confirmar_exclusao()`, badge de situação com cor + texto, métrica de lucro com o destaque de "Risco de caixa"); verificar com testes unitários de `ui/formatos.py` (incluindo valores negativos e milhares)

## 2. Domínio: regras puras (B02)

- [x] 2.1 Implementar `app/dominio/dinheiro.py` (parse de string/Decimal, rejeição de mais de 2 casas e de não numéricos, conversão centavos↔Decimal); verificar com testes unitários cobrindo DEF-02 (0,10+0,20+0,30 = 0,60) e entradas inválidas
- [x] 2.2 Implementar `app/dominio/despesas.py` (enum `Categoria`, validação de descrição, `mes_referencia` AAAA-MM com mês 01–12, valor >= 0); verificar com testes unitários incluindo `test_def01_valor_negativo_rejeitado` e valor zero aceito
- [x] 2.3 Implementar `app/dominio/debitos.py` (enum `StatusDebito` PENDENTE/RECEBIDO, validação com valor > 0, `mes_do_debito()`, `esta_atrasado(debito, hoje)` do D11); verificar com testes unitários de atraso (vencido pendente, vencido recebido, vence hoje)
- [x] 2.4 Implementar `app/dominio/lucro.py` (`calcular_lucro_esperado` com a fórmula provisória do D1 e a constante textual da fórmula) e `app/dominio/resumo.py` (`ResumoMensal` + `consolidar(lancamentos, debitos, mes, hoje)` com totais por categoria, previsto/recebido/pendente/atrasado); verificar com testes unitários de CT-04, do lucro de 1229,55 e de lucro negativo

## 3. Persistência

- [x] 3.1 Implementar `app/persistencia/modelos.py` (tabelas `usuario`, `sessao`, `cliente`, `debito_a_receber`, `lancamento_despesa` com centavos em `INTEGER` via `TypeDecorator` (D5), CHECKs de valor/categoria/status/perfil, índices em `mes_referencia` e `previsao_pagamento`, FK `ON DELETE RESTRICT`); verificar com testes de integração de que os CHECKs rejeitam despesa negativa, débito com valor 0 e categoria inválida
- [x] 3.2 Implementar `app/persistencia/repositorios.py` (`UsuarioRepo`, `DespesaRepo` com filtro por mês/categoria, `ClienteRepo`, `DebitoRepo` com filtro por mês/cliente/status); verificar com testes de integração de CRUD e filtros, incluindo débito com `cliente_id` inexistente rejeitado e exclusão de cliente com débito bloqueada pela FK

## 4. Autenticação e acesso (B13)

- [x] 4.1 Implementar `app/aplicacao/autenticacao.py` (hash bcrypt, login que cria a sessão com token e expiração de 8h, logout que apaga a sessão, resolução do usuário a partir do token); verificar com testes de integração de login válido, inválido (mensagem genérica), token expirado e logout invalidando o token
- [x] 4.2 Implementar `scripts/seed.py` (cria os usuários `financeiro`/FINANCEIRO e `ceo`/CEO com senhas vindas de variáveis de ambiente ou padrão documentado; idempotente, sem duplicar login; `--demo` carrega dados de exemplo) e o alvo `make seed`; verificar com um teste de que rodar o seed duas vezes mantém 2 usuários e que a senha persistida difere do texto puro
- [x] 4.3 Criar `app/api/main.py`, `app/api/deps.py` (sessão do banco, `usuario_atual`, `exigir_perfil`) e `app/api/rotas_auth.py` (`POST /auth/login`, `POST /auth/logout`, `GET /auth/me`); verificar com testes de sistema via `TestClient` de que rotas sem token retornam 401

## 5. Despesas (B04, B05, B06, B08, B11)

- [x] 5.1 Implementar `app/aplicacao/despesas.py` (cadastrar, listar por mês/categoria, obter, editar, excluir, usando as validações do domínio) e `app/api/rotas_despesas.py` + esquemas Pydantic (valores como string decimal), restritos a FINANCEIRO; verificar com testes de sistema `test_ct01_cadastrar_custo_fixo`, criação nas três categorias, campo ausente → 422, edição inválida preservando os dados, 404 em registro inexistente e CEO → 403
- [x] 5.2 Criar `ui/cliente_api.py` (wrapper httpx com token na sessão), `ui/app.py` (login, logout e navegação por perfil) e `ui/paginas/lancamentos.py` (formulário com seletor de categoria, listagem por mês/categoria, edição, exclusão via `st.dialog` Confirmar/Cancelar do D9); verificar manualmente com `make run` cadastrando, editando e excluindo um lançamento de cada categoria, e com `tests/ui/test_def03_cancelar_exclusao_lancamento.py` (AppTest com API simulada: o Cancelar não chama DELETE)

## 6. Clientes e débitos (B07, B12 parcial)

- [x] 6.1 Implementar `app/aplicacao/clientes_debitos.py` (CRUD de cliente com exclusão bloqueada → erro de conflito; CRUD de débito; alteração de status restrita a PENDENTE/RECEBIDO; campo `atrasado` calculado com a data atual) e `app/api/rotas_clientes_debitos.py`, restritos a FINANCEIRO; verificar com testes de sistema `test_ct02_cadastrar_debito_cliente_existente`, `test_ct03_marcar_recebido`, status "PARCIAL" → 422, exclusão de cliente com débito → 409, mudança de previsão trocando de mês e CEO → 403
- [x] 6.2 Criar `ui/paginas/clientes_debitos.py` (cadastro/edição de cliente; cadastro de débito com seleção de cliente; listagem por mês com filtros por cliente/situação e destaque de atrasados; botão de marcar recebido/pendente; exclusões com `st.dialog`); verificar manualmente com `make run` e com o teste AppTest de cancelamento da exclusão de débito

## 7. Consolidação mensal e lucro (B09, B10)

- [x] 7.1 Implementar `app/aplicacao/consolidacao.py` e `app/api/rotas_resumo.py` (`GET /resumo/{mes}` aceito para FINANCEIRO e CEO; retorna totais por categoria, previsto/recebido/pendente, atrasado total/qtd, lucro e o texto da fórmula); verificar com testes de sistema `test_ct04_resumo_totais`, `test_ct05_exclusao_recalcula_resumo`, o CT-03 refletido no resumo (previsto constante, recebido/pendente mudam), mês vazio zerado e CEO → 200
- [x] 7.2 Criar `ui/paginas/resumo.py` (seletor de mês com padrão no mês corrente, métricas por categoria, bloco de recebimentos com recebido/pendente/atrasado, lucro com a fórmula e o selo "provisória", destaque quando negativo) e garantir que o CEO veja só esta página; verificar manualmente com `make run` logado como `ceo` e como `financeiro`
- [x] 7.3 Criar um teste de desempenho em `tests/system` que carrega 1000 lançamentos e 500 débitos e verifica que `GET /resumo/{mes}`, a listagem de lançamentos e um POST respondem em menos de 3s (RNF02)

## 8. Documentação e preparação para a Etapa 8 (B14–B16)

- [x] 8.1 Escrever o `README.md` (visão geral, mapa camadas/módulos → pastas conforme D4, pré-requisitos, `make install/seed/run/test`, usuários de demonstração, onde alterar a fórmula do lucro, divergências em relação aos documentos das etapas conforme o design.md); verificar seguindo o README do zero num clone limpo até ver o resumo no navegador
- [x] 8.2 Executar a suíte completa (`make test`) e verificar que todos os testes CT-01..CT-05 e DEF-01..DEF-03 passam, registrando a saída como evidência para o relatório final
- [x] 8.3 Executar o roteiro de demonstração ponta a ponta com `make seed-demo` + `make run` (login financeiro → cadastros → marcar recebido → resumo; login ceo → só resumo; tentativa de alteração negada) e verificar que cada passo funciona conforme as specs

## Workflow follow-up

- Validar a fórmula do lucro com Financeiro/CEO/professor (B01) e, se mudar, abrir uma nova change alterando `consolidacao-mensal`.
- Atualizar o quadro Trello e o diário de projeto com o progresso desta change.
- Arquivar a change depois da revisão (`openspec archive implementar-organizador-financeiro`).
