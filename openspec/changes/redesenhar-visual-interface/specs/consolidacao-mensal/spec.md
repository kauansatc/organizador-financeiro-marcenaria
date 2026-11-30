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

### Requirement: Atalho do aviso de atraso no resumo
Para o perfil FINANCEIRO, o aviso de atraso do resumo SHALL ter o botão "Ver atrasados", que abre a tela de Débitos com o filtro de situação "Atrasado". O perfil CEO MUST NOT ver o botão, porque não tem acesso a Débitos.

#### Scenario: Financeiro
- **WHEN** um usuário FINANCEIRO clica em "Ver atrasados" no resumo
- **THEN** abre a tela de Débitos com a situação "Atrasado" selecionada

#### Scenario: CEO
- **WHEN** um usuário CEO vê o resumo de um mês com débitos atrasados
- **THEN** o aviso aparece sem o botão "Ver atrasados"
