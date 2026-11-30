# Execução da suíte — 30/11/2026 10:56 — Python 3.14.4

## Casos da Etapa 7 (CT-01..CT-05, DEF-01..DEF-03)
tests/system/test_clientes_debitos_api.py::test_ct02_cadastrar_debito_cliente_existente PASSED [  3%]
tests/system/test_clientes_debitos_api.py::test_ct03_marcar_recebido_e_desfazer PASSED [  6%]
tests/system/test_despesas_api.py::test_ct01_cadastrar_custo_fixo PASSED [ 10%]
tests/system/test_despesas_api.py::test_def01_valor_negativo_422 PASSED  [ 13%]
tests/system/test_resumo_api.py::test_ct04_resumo_totais PASSED          [ 16%]
tests/system/test_resumo_api.py::test_ct03_situacao_reflete_no_resumo PASSED [ 20%]
tests/system/test_resumo_api.py::test_ct05_exclusao_recalcula_resumo PASSED [ 23%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_def03_cancelar_exclusao_de_debito PASSED [ 26%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_confirmar_exclusao_de_debito PASSED [ 30%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_aviso_geral_inclui_atraso_de_outro_mes PASSED [ 33%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_ver_atrasados_aplica_o_filtro_e_some PASSED [ 36%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_mes_atual_retira_o_filtro_atrasado PASSED [ 40%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_filtro_atrasado_ignora_mes PASSED [ 43%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_tabela_de_debitos PASSED [ 46%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_pendente_selecionado_oferece_so_marcar_recebido PASSED [ 50%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_recebido_selecionado_oferece_marcar_pendente PASSED [ 53%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_clicar_no_debito_abre_dialogo_de_edicao PASSED [ 56%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_exclusao_de_cliente_avisa_a_regra PASSED [ 60%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_cliente_sem_nome_nao_chama_api PASSED [ 63%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_def03_cancelar_nao_exclui PASSED [ 66%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_confirmar_exclui PASSED [ 70%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_lista_mostra_lancamento_em_tabela PASSED [ 73%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_mes_atual_desabilitado_no_mes_corrente_e_volta_ao_mes PASSED [ 76%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_lista_vazia PASSED [ 80%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_obrigatorios_vazios_listados_sem_chamar_api PASSED [ 83%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_clicar_na_linha_abre_dialogo_preenchido_e_fechar_nao_altera PASSED [ 86%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_salvar_edicao_chama_api PASSED [ 90%]
tests/unit/test_despesas.py::test_def01_valor_negativo_rejeitado PASSED  [ 93%]
tests/unit/test_dinheiro.py::test_def02_soma_sem_erro_de_arredondamento PASSED [ 96%]
tests/unit/test_resumo.py::test_ct04_totais_por_categoria_somente_do_mes PASSED [100%]
====================== 30 passed, 157 deselected in 3.29s ======================

## Suíte completa
RNF02: resumo 0.017s · listagem 0.008s · cadastro 0.005s
187 passed in 11.14s

## Verificação da interface no navegador (change redesenhar-visual-interface, tarefa 5.4)

Roteiro de `.agents/README.md` (agent-browser, Chrome headless), banco de `make seed-demo`. Telas de 1366×900 e 390×844, perfis Financeiro e CEO.

| Verificação | Resultado |
|---|---|
| Clicar na linha abre o diálogo com o registro preenchido e Excluir | ok (lançamento "Aluguel do galpão"; débito com Marcar pendente quando recebido) |
| Fechar o diálogo (X) desmarca a linha | ok (nenhuma linha marcada depois de fechar) |
| Excluir → confirmação no diálogo → Cancelar volta ao formulário (DEF-03) | ok (o débito continua na lista) |
| Marcar recebido no diálogo fecha o diálogo e atualiza situação e aviso | ok (aviso passou de 2 para 1 débito em atraso) |
| "Ver atrasados" em Débitos aplica o filtro e desabilita o mês | ok (botão some com o filtro aplicado) |
| "Mês atual" desabilitado no mês corrente; em Débitos retira o filtro Atrasado | ok |
| "Ver atrasados" no Resumo (Financeiro) abre Débitos filtrado | ok (também saindo da visão Clientes) |
| CEO: aviso de atraso sem o botão "Ver atrasados" | ok |
| 390px: tabela rola na horizontal; diálogo e "Mês atual" visíveis | ok |

## Verificação da interface no navegador (change redesenhar-visual-interface, tarefa 4.2) — histórico: a barra de ações foi substituída pelo diálogo ao clicar na linha

Roteiro de `.agents/README.md` (agent-browser, Chrome headless), banco de `make seed-demo`. Telas de 1366×900 e 390×844, perfis Financeiro e CEO.

| Verificação | Resultado |
|---|---|
| Fonte IBM Plex Sans carregada (`document.fonts.check`) em `/entrar` e na interface | ok (`true`) |
| Requisições de fonte só para o próprio servidor | ok (todas em `localhost`; nenhuma para outro domínio) |
| Tabela de lançamentos: valores em R$ à direita, total no rodapé | ok |
| Cabeçalho Valor ordena por número | ok (R$ 150,00 < R$ 300,00 < R$ 820,45 < R$ 2.500,00) |
| Linha selecionada na tabela ordenada abre o registro certo em Editar | ok ("Chapas de MDF") |
| Sem seleção, Editar e Excluir desabilitados; com seleção, habilitados | ok |
| Débito recebido selecionado oferece só "Marcar pendente"; atrasado → "Marcar recebido" atualiza situação e aviso | ok (aviso passou de 2 para 1 débito em atraso) |
| Excluir → diálogo → Cancelar não exclui (DEF-03) | ok (o débito continua na lista) |
| 390px: tabela rola na horizontal e ações ficam visíveis acima dela | ok |
| Resumo: três indicadores de largura igual, fórmula provisória logo abaixo, detalhamento em tabela | ok |
| CEO: só o resumo | ok |
| `document.cookie` não contém `organizador_sessao` (HttpOnly) | ok (`false`) |

## Verificação da interface no navegador (change melhorar-ux-interface, tarefa 5.2) — histórico: as listas em cartões foram substituídas por tabelas

Roteiro de `.agents/README.md` (agent-browser 0.45, Chrome headless), banco de `make seed-demo` e um débito extra pendente com previsão em 10/10/2026. Telas de 1366×900 e 390×844, perfis Financeiro e CEO.

| Verificação | Resultado |
|---|---|
| `/` sem sessão redireciona para `/entrar` | ok (303) |
| Senha errada: "Login ou senha inválidos.", login preservado | ok |
| Login → interface; F5 e nova aba continuam autenticados | ok (`/auth/me` validado uma vez por sessão do navegador) |
| `document.cookie` não contém `organizador_sessao` (HttpOnly) | ok (`false`) |
| "Sair" → `/sair` → `/entrar`; a API registra `POST /auth/logout 204` | ok |
| Linhas de débito a 1366px numa só faixa | ok (as três linhas com 80px de altura; antes Excluir quebrava para uma segunda linha) |
| Rótulos dos filtros na mesma altura | ok (233px nos três; antes, "Situação" ficava 8px abaixo) |
| Aviso de atraso inclui o débito de outubro | ok ("3 débito(s) em atraso, somando R$ 5.250,00 (todos os meses)") |
| Situação "Atrasado" lista outubro e desabilita o mês | ok |
| Resumo: variação contra o mês anterior e selo "Lucro positivo" | ok |
| CEO: só o resumo, sem "CEO / CEO" na sidebar | ok |
