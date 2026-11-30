# Spec Delta

## ADDED Requirements

### Requirement: Registros listados em tabela
Lançamentos, débitos e clientes SHALL ser listados numa tabela com uma linha por registro e colunas com cabeçalho. Valores SHALL aparecer em reais, alinhados à direita. Datas SHALL aparecer em DD/MM/AAAA. A situação do débito SHALL aparecer como texto: Pendente, Recebido ou Atrasado.

#### Scenario: Tabela de débitos
- **WHEN** a lista de débitos de dezembro é exibida
- **THEN** cada débito ocupa uma linha com as colunas Descrição, Cliente, Previsão, Valor e Situação, e o valor aparece como "R$ 750,00", alinhado à direita

#### Scenario: Tela estreita
- **WHEN** a tabela é exibida numa janela de 390px de largura
- **THEN** a tabela rola na horizontal e as ações continuam visíveis acima dela

### Requirement: Ações sobre a linha selecionada
O usuário SHALL selecionar uma única linha da tabela para agir sobre ela. Uma barra acima da tabela SHALL oferecer Editar e Excluir e, nos débitos, Marcar recebido ou Marcar pendente, conforme a situação. Sem linha selecionada, as ações MUST ficar desabilitadas.

#### Scenario: Nada selecionado
- **WHEN** a tabela de lançamentos é exibida sem linha selecionada
- **THEN** os botões Editar e Excluir aparecem desabilitados

#### Scenario: Débito pendente selecionado
- **WHEN** o usuário seleciona um débito pendente
- **THEN** a barra oferece Editar, Excluir e Marcar recebido, e não oferece Marcar pendente

#### Scenario: Excluir passa pela confirmação
- **WHEN** o usuário seleciona um lançamento e clica em Excluir
- **THEN** abre o diálogo de confirmação, e nada é excluído até ele confirmar

## REMOVED Requirements

### Requirement: Linha de registro em uma única faixa
**Reason**: As listas deixam de ser cartões e viram tabela, que já mantém cada registro numa linha.
**Migration**: Ver "Registros listados em tabela".

### Requirement: Ações secundárias agrupadas
**Reason**: As ações passam a ficar numa barra única sobre a linha selecionada, sem um menu por registro.
**Migration**: Ver "Ações sobre a linha selecionada".
