# Spec Delta

## ADDED Requirements

### Requirement: Consulta de débitos atrasados de todos os meses
O sistema SHALL listar todos os débitos atrasados, isto é, com situação PENDENTE e previsão de pagamento anterior à data atual, de qualquer mês, ordenados pela previsão (mais antiga primeiro). O filtro por cliente MAY ser aplicado. A consulta é exclusiva do perfil FINANCEIRO.

#### Scenario: Atraso de mês anterior
- **WHEN** existe um débito PENDENTE com previsão em 10/10/2026, hoje é 28/11/2026, e a consulta de atrasados é feita
- **THEN** o débito aparece na lista, mesmo sem nenhum mês selecionado

#### Scenario: Recebido não aparece
- **WHEN** um débito com previsão vencida está com situação RECEBIDO
- **THEN** ele não aparece na consulta de atrasados

#### Scenario: CEO não consulta
- **WHEN** um usuário CEO solicita a consulta de atrasados
- **THEN** o sistema recusa com acesso negado

### Requirement: Aviso geral de atraso na tela de débitos
A tela de débitos SHALL exibir, independentemente do mês selecionado, a quantidade e o valor total de todos os débitos atrasados. Ela MUST permitir ver essa lista pelo filtro de situação "Atrasado", que ignora o mês selecionado.

#### Scenario: Aviso com outro mês selecionado
- **WHEN** há um débito atrasado de outubro e a tela mostra dezembro
- **THEN** o aviso informa 1 débito em atraso e o valor total dele

#### Scenario: Filtro Atrasado
- **WHEN** o usuário escolhe a situação "Atrasado"
- **THEN** a lista mostra todos os débitos atrasados de qualquer mês, e o seletor de mês fica desabilitado
