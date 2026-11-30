# Spec Delta

## MODIFIED Requirements

### Requirement: Aviso geral de atraso na tela de débitos
A tela de débitos SHALL exibir, independentemente do mês selecionado, a quantidade e o valor total de todos os débitos atrasados. Junto ao aviso SHALL haver o botão "Ver atrasados", que aplica o filtro de situação "Atrasado"; esse filtro ignora o mês selecionado. Com o filtro já aplicado, o botão MUST NOT aparecer.

#### Scenario: Aviso com outro mês selecionado
- **WHEN** há um débito atrasado de outubro e a tela mostra dezembro
- **THEN** o aviso informa 1 débito em atraso e o valor total dele

#### Scenario: Filtro Atrasado
- **WHEN** o usuário escolhe a situação "Atrasado"
- **THEN** a lista mostra todos os débitos atrasados de qualquer mês, e o seletor de mês fica desabilitado

#### Scenario: Ver atrasados
- **WHEN** a tela mostra dezembro e o usuário clica em "Ver atrasados"
- **THEN** a lista mostra os atrasados de todos os meses, o seletor de mês fica desabilitado e o botão some
