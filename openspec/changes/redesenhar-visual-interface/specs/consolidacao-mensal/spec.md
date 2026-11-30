# Spec Delta

## ADDED Requirements

### Requirement: Indicadores principais do resumo
O resumo SHALL abrir com três indicadores, nesta ordem: lucro esperado, recebimentos previstos e total de despesas. Os totais por categoria e por situação (recebido, pendente e atrasado) SHALL aparecer logo abaixo, numa tabela de detalhamento. Os valores e as regras de cálculo não mudam.

#### Scenario: Resumo de novembro
- **WHEN** o usuário abre o resumo de 2026-11
- **THEN** os três primeiros indicadores são lucro esperado, recebimentos previstos e total de despesas

#### Scenario: Detalhamento
- **WHEN** o resumo de 2026-11 é exibido
- **THEN** a tabela de detalhamento lista custos fixos, custos variáveis, despesas variadas, recebido, pendente e atrasado, com os mesmos valores devolvidos pela API
