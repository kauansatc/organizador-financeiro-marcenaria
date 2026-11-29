# Execução da suíte — 28/11/2026 23:27 — Python 3.14.4

## Casos da Etapa 7 (CT-01..CT-05, DEF-01..DEF-03)
tests/system/test_clientes_debitos_api.py::test_ct02_cadastrar_debito_cliente_existente PASSED
tests/system/test_clientes_debitos_api.py::test_ct03_marcar_recebido_e_desfazer PASSED
tests/system/test_despesas_api.py::test_ct01_cadastrar_custo_fixo PASSED
tests/system/test_despesas_api.py::test_def01_valor_negativo_422 PASSED
tests/system/test_resumo_api.py::test_ct04_resumo_totais PASSED
tests/system/test_resumo_api.py::test_ct03_situacao_reflete_no_resumo PASSED
tests/system/test_resumo_api.py::test_ct05_exclusao_recalcula_resumo PASSED
tests/ui/test_def03_cancelar_exclusao_debito.py::test_def03_cancelar_exclusao_de_debito PASSED
tests/ui/test_def03_cancelar_exclusao_debito.py::test_confirmar_exclusao_de_debito PASSED
tests/ui/test_def03_cancelar_exclusao_debito.py::test_atraso_destacado PASSED
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_def03_cancelar_nao_exclui PASSED
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_confirmar_exclui PASSED
tests/ui/test_def03_cancelar_exclusao_lancamento.py::test_lista_mostra_lancamento_formatado PASSED
tests/unit/test_despesas.py::test_def01_valor_negativo_rejeitado PASSED
tests/unit/test_dinheiro.py::test_def02_soma_sem_erro_de_arredondamento PASSED
tests/unit/test_resumo.py::test_ct04_totais_por_categoria_somente_do_mes PASSED
====================== 16 passed, 114 deselected in 1.76s ======================

## Suíte completa
RNF02: resumo 0.043s · listagem 0.008s · cadastro 0.011s
130 passed in 8.19s
