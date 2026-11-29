# Spec Delta

## ADDED Requirements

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
