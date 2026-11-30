# Spec Delta

## ADDED Requirements

### Requirement: Registros listados em tabela
Lançamentos, débitos e clientes SHALL ser listados numa tabela com uma linha por registro e colunas com cabeçalho. Valores SHALL aparecer em reais, alinhados à direita. Datas SHALL aparecer em DD/MM/AAAA. A situação do débito SHALL aparecer como texto: Pendente, Recebido ou Atrasado.

#### Scenario: Tabela de débitos
- **WHEN** a lista de débitos de dezembro é exibida
- **THEN** cada débito ocupa uma linha com as colunas Descrição, Cliente, Previsão, Valor e Situação, e o valor aparece como "R$ 750,00", alinhado à direita

#### Scenario: Tela estreita
- **WHEN** a tabela é exibida numa janela de 390px de largura
- **THEN** a tabela rola na horizontal e clicar numa linha continua abrindo o registro

### Requirement: Registro aberto ao clicar na linha
Clicar numa linha da tabela SHALL abrir um diálogo com o registro preenchido no formulário de edição e as ações sobre ele: Salvar e Excluir e, nos débitos, Marcar recebido ou Marcar pendente, conforme a situação. Excluir SHALL pedir confirmação dentro do mesmo diálogo, e nada é excluído até o usuário confirmar. Fechar o diálogo SHALL desmarcar a linha. A tela MUST NOT ter uma barra de ações separada da tabela.

#### Scenario: Abrir lançamento
- **WHEN** o usuário clica na linha "Chapas de MDF"
- **THEN** abre o diálogo com descrição, categoria, valor e mês preenchidos

#### Scenario: Débito pendente
- **WHEN** o usuário clica num débito pendente
- **THEN** o diálogo oferece Marcar recebido e não oferece Marcar pendente

#### Scenario: Excluir com Cancelar
- **WHEN** o usuário clica em Excluir no diálogo e depois em Cancelar
- **THEN** o diálogo volta ao formulário e o registro continua na lista

#### Scenario: Fechar sem salvar
- **WHEN** o usuário fecha o diálogo sem salvar
- **THEN** o registro não muda e a linha fica desmarcada

### Requirement: Atalho para o mês atual
As telas de Lançamentos, Débitos e Resumo SHALL ter um botão "Mês atual" junto ao seletor de mês, que seleciona o mês corrente. O botão MUST ficar desabilitado quando o mês corrente já estiver selecionado. Na tela de Débitos, o botão também SHALL retirar o filtro de situação Atrasado.

#### Scenario: Voltar ao mês atual
- **WHEN** Lançamentos mostra outubro e o usuário clica em "Mês atual"
- **THEN** a lista passa a mostrar os lançamentos do mês corrente

#### Scenario: Já no mês atual
- **WHEN** o mês corrente está selecionado
- **THEN** o botão "Mês atual" aparece desabilitado

#### Scenario: Débitos com filtro Atrasado
- **WHEN** Débitos está com o filtro Atrasado e o usuário clica em "Mês atual"
- **THEN** o filtro Atrasado sai e a lista mostra os débitos do mês corrente

## REMOVED Requirements

### Requirement: Linha de registro em uma única faixa
**Reason**: As listas deixam de ser cartões e viram tabela, que já mantém cada registro numa linha.
**Migration**: Ver "Registros listados em tabela".

### Requirement: Ações secundárias agrupadas
**Reason**: As ações passam para o diálogo aberto ao clicar na linha, sem um menu por registro.
**Migration**: Ver "Registro aberto ao clicar na linha".
