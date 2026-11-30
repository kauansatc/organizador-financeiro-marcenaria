# consolidacao-mensal Specification

## Purpose

Consolidar, para um mês selecionado, os totais de despesas por categoria, os recebimentos previstos e o lucro esperado, oferecendo ao Financeiro e ao CEO a visão de previsibilidade do caixa (RF08, RF09, HU06, HU07).

## Requirements

### Requirement: Seleção do mês do resumo
O sistema SHALL apresentar o resumo de um mês (AAAA-MM) escolhido pelo usuário, sugerindo o mês corrente por padrão.

#### Scenario: Mês padrão
- **WHEN** o usuário abre o resumo sem escolher mês
- **THEN** é apresentado o resumo do mês corrente

#### Scenario: Mês sem dados
- **WHEN** o usuário consulta um mês sem lançamentos nem débitos
- **THEN** todos os totais e o lucro esperado são apresentados como 0,00

### Requirement: Totais de despesas por categoria
O resumo SHALL apresentar separadamente o total de custos fixos, de custos variáveis e de despesas variadas do mês, cada um igual à soma exata dos lançamentos daquela categoria com aquele mês de referência.

#### Scenario: Totais corretos (CT-04)
- **WHEN** 2026-11 tem custos fixos de 2500,00 e 300,00, um custo variável de 820,45 e uma despesa variada de 150,00
- **THEN** o resumo de 2026-11 apresenta custos fixos 2800,00, custos variáveis 820,45 e despesas variadas 150,00

#### Scenario: Lançamentos de outros meses não entram
- **WHEN** existe um custo fixo em 2026-10
- **THEN** ele não compõe o total de custos fixos de 2026-11

### Requirement: Recebimentos previstos do mês
O resumo SHALL apresentar o total de recebimentos previstos como a soma de todos os débitos com previsão de pagamento no mês, independentemente da situação. Também MUST apresentar quanto desse total já foi recebido, quanto está pendente e quanto está atrasado.

#### Scenario: Divisão por situação
- **WHEN** 2026-12 tem um débito RECEBIDO de 1000,00 e um PENDENTE de 4000,00
- **THEN** o resumo apresenta recebimentos previstos 5000,00, recebido 1000,00 e pendente 4000,00

#### Scenario: Mudança de situação reflete no resumo (CT-03)
- **WHEN** o débito PENDENTE de 4000,00 é marcado como RECEBIDO
- **THEN** o total de recebimentos previstos continua 5000,00, recebido passa a 5000,00 e pendente a 0,00

#### Scenario: Atrasados destacados
- **WHEN** um débito PENDENTE do mês consultado tem previsão anterior à data atual
- **THEN** o resumo indica o valor total atrasado e a quantidade de débitos atrasados

### Requirement: Lucro esperado mensal
O resumo SHALL apresentar o lucro esperado calculado pela fórmula provisória: recebimentos previstos − custos fixos − custos variáveis − despesas variadas. A interface MUST exibir a fórmula utilizada e indicar que ela é provisória, pendente de validação. O resultado pode ser negativo.

#### Scenario: Cálculo com dados conhecidos (HU07)
- **WHEN** um mês tem recebimentos previstos de 5000,00, custos fixos de 2800,00, custos variáveis de 820,45 e despesas variadas de 150,00
- **THEN** o lucro esperado apresentado é 1229,55

#### Scenario: Lucro negativo
- **WHEN** as despesas do mês superam os recebimentos previstos
- **THEN** o lucro esperado é apresentado como valor negativo e destacado como risco de caixa

#### Scenario: Fórmula visível
- **WHEN** o usuário visualiza o lucro esperado
- **THEN** a fórmula utilizada é exibida junto ao valor com a indicação de que é provisória

### Requirement: Resumo sempre derivado dos registros
O resumo MUST ser calculado a partir dos lançamentos e débitos existentes no momento da consulta, sem armazenar totais. Qualquer inclusão, edição, exclusão ou mudança de situação SHALL ser refletida na consulta seguinte.

#### Scenario: Exclusão recalcula resumo (CT-05)
- **WHEN** um custo variável de 820,45 de 2026-11 é excluído com confirmação
- **THEN** a consulta seguinte do resumo de 2026-11 apresenta custos variáveis sem esse valor e o lucro esperado recalculado

### Requirement: Desempenho das consultas comuns
Abrir o resumo mensal, consultar lançamentos e salvar um registro SHALL responder em até 3 segundos em ambiente local com massa de teste de ao menos 1000 lançamentos e 500 débitos (RNF02).

#### Scenario: Resumo com massa de teste
- **WHEN** o resumo de um mês é consultado com a massa de teste carregada
- **THEN** a resposta é obtida em até 3 segundos

### Requirement: Comparação do lucro esperado com o mês anterior
O resumo mensal SHALL exibir, junto ao lucro esperado, a diferença em reais em relação ao lucro esperado do mês anterior, calculado pela mesma fórmula. O sinal da diferença MUST ser indicado por texto e por cor, nunca só pela cor.

#### Scenario: Lucro maior que no mês anterior
- **WHEN** o lucro esperado de novembro é R$ 1.729,55 e o de outubro é R$ 1.000,00
- **THEN** o resumo de novembro mostra a variação "+R$ 729,55" em verde, com seta para cima

#### Scenario: Mês anterior sem registros
- **WHEN** o mês anterior não tem lançamentos nem débitos
- **THEN** a variação é calculada contra lucro R$ 0,00

### Requirement: Situação do lucro sinalizada
O resumo SHALL rotular o lucro esperado como "Lucro positivo" quando for maior que zero e como "Risco de caixa" quando for negativo, usando cor e texto.

#### Scenario: Lucro positivo
- **WHEN** o lucro esperado do mês é R$ 1.729,55
- **THEN** o resumo mostra o selo verde "Lucro positivo"

#### Scenario: Lucro negativo
- **WHEN** o lucro esperado do mês é −R$ 200,00
- **THEN** o resumo mostra o selo vermelho "Risco de caixa"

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
