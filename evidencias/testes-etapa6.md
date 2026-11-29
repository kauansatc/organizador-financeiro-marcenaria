# Execução da suíte — 29/11/2026 00:10 — Python 3.14.4

## Casos da Etapa 7 (CT-01..CT-05, DEF-01..DEF-03)
tests/system/test_clientes_debitos_api.py::test_ct02_cadastrar_debito_cliente_existente PASSED [  4%]
tests/system/test_clientes_debitos_api.py::test_ct03_marcar_recebido_e_desfazer PASSED [  8%]
tests/system/test_despesas_api.py::test_ct01_cadastrar_custo_fixo PASSED [ 12%]
tests/system/test_despesas_api.py::test_def01_valor_negativo_422 PASSED  [ 16%]
tests/system/test_resumo_api.py::test_ct04_resumo_totais PASSED          [ 20%]
tests/system/test_resumo_api.py::test_ct03_situacao_reflete_no_resumo PASSED [ 25%]
tests/system/test_resumo_api.py::test_ct05_exclusao_recalcula_resumo PASSED [ 29%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_def03_cancelar_exclusao_de_debito PASSED [ 33%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_confirmar_exclusao_de_debito PASSED [ 37%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_aviso_geral_inclui_atraso_de_outro_mes PASSED [ 41%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_filtro_atrasado_ignora_mes PASSED [ 45%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_marcar_recebido_e_acao_principal_da_linha PASSED [ 50%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_editar_debito_em_dialogo PASSED [ 54%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_exclusao_de_cliente_avisa_a_regra PASSED [ 58%]
tests/ui/test_def03_cancelar_exclusao_debito.py::test_cliente_sem_nome_nao_chama_api PASSED [ 62%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_def03_cancelar_nao_exclui PASSED [ 66%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_confirmar_exclui PASSED [ 70%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_lista_mostra_lancamento_formatado PASSED [ 75%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_obrigatorios_vazios_listados_sem_chamar_api PASSED [ 79%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_editar_abre_dialogo_preenchido_e_fechar_nao_altera PASSED [ 83%]
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_salvar_edicao_chama_api PASSED [ 87%]
tests/unit/test_despesas.py::test_def01_valor_negativo_rejeitado PASSED  [ 91%]
tests/unit/test_dinheiro.py::test_def02_soma_sem_erro_de_arredondamento PASSED [ 95%]
tests/unit/test_resumo.py::test_ct04_totais_por_categoria_somente_do_mes PASSED [100%]
====================== 24 passed, 140 deselected in 2.76s ======================

## Suíte completa
RNF02: resumo 0.016s · listagem 0.007s · cadastro 0.008s
164 passed in 10.43s

## Verificação da interface no navegador (change melhorar-ux-interface, tarefa 5.2)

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
