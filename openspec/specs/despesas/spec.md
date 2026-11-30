# despesas Specification

## Purpose

Permitir ao Financeiro registrar, consultar, corrigir e remover manualmente os lançamentos de saída da marcenaria (custos fixos, custos variáveis e despesas variadas), organizados por mês de referência (RF01–RF03, RF06, RF07, RF10).

## Requirements

### Requirement: Cadastro de lançamento de despesa
O sistema SHALL permitir cadastrar um lançamento informando categoria (CUSTO_FIXO, CUSTO_VARIAVEL ou DESPESA_VARIADA), descrição, valor e mês de referência (AAAA-MM). Todos os campos são obrigatórios e os dados são inseridos manualmente.

#### Scenario: Cadastrar custo fixo válido (CT-01)
- **WHEN** o Financeiro informa categoria CUSTO_FIXO, descrição "Aluguel", valor 2500,00 e mês 2026-11 e salva
- **THEN** o lançamento é registrado com identificador único e passa a compor o total de custos fixos do resumo de 2026-11

#### Scenario: Cadastrar custo variável
- **WHEN** o Financeiro cadastra um lançamento válido da categoria CUSTO_VARIAVEL
- **THEN** o lançamento é registrado e compõe o total de custos variáveis do mês informado

#### Scenario: Cadastrar despesa variada
- **WHEN** o Financeiro cadastra um lançamento válido da categoria DESPESA_VARIADA
- **THEN** o lançamento é registrado identificado como despesa variada e compõe o total dessa categoria no mês

### Requirement: Validação dos campos do lançamento
O sistema MUST rejeitar, sem salvar, lançamentos com descrição vazia, mês ausente ou fora do formato AAAA-MM, categoria fora das três permitidas, ou valor ausente, não numérico, negativo ou com mais de duas casas decimais. Valor zero é aceito.

#### Scenario: Campo obrigatório ausente
- **WHEN** o Financeiro tenta salvar um lançamento sem descrição, sem valor ou sem mês
- **THEN** o sistema impede o salvamento e indica o campo inválido

#### Scenario: Valor negativo (DEF-01)
- **WHEN** o Financeiro informa valor -10,00 em um custo variável
- **THEN** o sistema rejeita o lançamento e nada é gravado

#### Scenario: Valor zero
- **WHEN** o Financeiro informa valor 0,00 com os demais campos válidos
- **THEN** o lançamento é registrado

#### Scenario: Valor com mais de duas casas decimais
- **WHEN** o Financeiro informa valor 10,005
- **THEN** o sistema rejeita o lançamento por precisão inválida

### Requirement: Precisão monetária
Valores monetários MUST ser armazenados, somados e exibidos com precisão exata de centavos, sem erro de arredondamento acumulado.

#### Scenario: Soma de vários lançamentos (DEF-02)
- **WHEN** existem no mesmo mês e categoria lançamentos de 0,10, 0,20 e 0,30
- **THEN** o total apresentado é exatamente 0,60

### Requirement: Consulta de lançamentos por mês e categoria
O sistema SHALL listar os lançamentos de um mês selecionado, podendo filtrar por categoria, exibindo descrição, categoria, valor e mês de cada registro.

#### Scenario: Consulta por mês
- **WHEN** o Financeiro consulta o mês 2026-11
- **THEN** são listados todos e somente os lançamentos com mês de referência 2026-11

#### Scenario: Consulta por mês e categoria
- **WHEN** o Financeiro consulta o mês 2026-11 filtrando CUSTO_FIXO
- **THEN** são listados apenas os custos fixos de 2026-11

#### Scenario: Mês sem lançamentos
- **WHEN** o Financeiro consulta um mês sem lançamentos
- **THEN** o sistema apresenta lista vazia, sem erro

### Requirement: Edição de lançamento
O sistema SHALL permitir editar descrição, valor, mês e categoria de um lançamento existente, aplicando as mesmas validações do cadastro.

#### Scenario: Editar valor
- **WHEN** o Financeiro altera o valor de um lançamento de 100,00 para 150,00 e salva
- **THEN** o lançamento passa a ter valor 150,00 e os totais do mês refletem a alteração

#### Scenario: Edição inválida
- **WHEN** o Financeiro edita um lançamento informando valor negativo
- **THEN** a edição é rejeitada e o lançamento mantém os dados anteriores

#### Scenario: Lançamento inexistente
- **WHEN** é solicitada a edição de um lançamento que não existe
- **THEN** o sistema informa que o registro não foi encontrado

### Requirement: Exclusão de lançamento com confirmação
O sistema SHALL excluir um lançamento somente após confirmação explícita do usuário. Sem a confirmação, o registro MUST permanecer inalterado.

#### Scenario: Excluir com confirmação (CT-05)
- **WHEN** o Financeiro solicita a exclusão de um lançamento e confirma
- **THEN** o registro é removido e os totais do resumo do mês são recalculados sem ele

#### Scenario: Exclusão cancelada (DEF-03)
- **WHEN** o Financeiro solicita a exclusão e cancela a confirmação
- **THEN** o lançamento continua existindo e os totais não mudam
